"""Golden tests — invariantes de dados (Fase 4).

Leem `dados/processado/` do repositório em modo SOMENTE-LEITURA, sem
rede. Protegem o que o artigo afirma ser verdade por construção:

- identidade do Anexo 2.9 do RMD: variação = emissão líquida + juros;
- fechamento RMD 2.8 (estimativa por título) × 2.9 (oficial);
- reprodução da decomposição do BNDES nº 67/2026;
- convenção de sinal do SGS 5727/5793 e identidade nominal = juros +
  primário.
"""
from __future__ import annotations

import pandas as pd
import pytest

from src.processa import indicadores as ind

pytestmark = pytest.mark.golden


# ------------------------------------------------- identidade Anexo 2.9
@pytest.fixture(scope="module")
def fat():
    df = ind.fatores_anuais()
    df["resid_pct"] = (
        (df.variacao_mi - (df.emissao_liq_mi + df.juros_apropriados_mi)
         ).abs() / df.variacao_mi.abs()) * 100
    return df


class TestIdentidadeAnexo29:
    def test_identidade_fecha_com_residuo_relativo_menor_1_por_cento(
            self, fat):
        # pior caso: 2014, 0,59% (arredondamento das planilhas do STN)
        assert fat.resid_pct.max() < 1.0
        assert int(fat.loc[fat.resid_pct.idxmax(), "ano"]) == 2014

    def test_2025_fecha_exato(self, fat):
        r = fat[fat.ano == 2025].iloc[0]
        assert abs(r.variacao_mi
                   - (r.emissao_liq_mi + r.juros_apropriados_mi)) < 1.0  # R$ 1 mi
        # valores publicados no README: 439 bi + 880 bi = 1.319 bi
        assert round(r.emissao_liq_mi / 1000) == 439
        assert round(r.juros_apropriados_mi / 1000) == 880
        assert round(r.variacao_mi / 1000) == 1319

    def test_cobertura_2007_a_2026(self, fat):
        assert fat.ano.min() == 2007
        assert fat.ano.max() >= 2025


# ------------------------------------------- fechamento RMD 2.8 × 2.9
@pytest.fixture(scope="module")
def fechamento():
    """Mesma conta do notebook 02 (cel. 11): estoque médio 12m por
    título × custo médio 12m por título, 2025."""
    fat = ind.fatores_anuais()
    cm = pd.read_parquet("dados/processado/rmd_custo_medio.parquet")
    dt = pd.read_parquet("dados/processado/rmd_detentores_titulo.parquet")
    c25 = cm[(cm.tabela == "estoque 12m") & (cm.data.dt.year == 2025)]
    custo = c25.groupby("escopo").taxa_pct_aa.mean() / 100
    e25 = (dt[dt.data.dt.year == 2025]
           .groupby(["titulo", "detentor"]).valor_bi.mean())
    tab = pd.DataFrame(
        {t: e25.xs(t) * custo.get(t, float("nan"))
         for t in ["LFT", "LTN", "NTN-B", "NTN-F"]}).fillna(0)
    estimado = tab.sum().sum()
    oficial = (fat.loc[fat.ano == 2025, "juros_apropriados_mi"]
               .iloc[0] / 1000)
    return estimado, oficial


class TestFechamentoTitulo28Versus29:
    def test_estimado_por_titulo_proximo_do_oficial(self, fechamento):
        estimado, oficial = fechamento
        # publicado: R$ 886 bi (2.8) vs R$ 880 bi (2.9) — diferença 0,7%
        assert abs(estimado - 886.4) < 1.0
        assert abs(oficial - 880.0) < 1.0
        desvio_pct = 100 * (estimado - oficial) / oficial
        assert 0 < desvio_pct < 2.0

    def test_ordem_grande_fechada(self, fechamento):
        estimado, oficial = fechamento
        # mesma família de dados: fecham na ordem de grandeza de R$ 10 bi
        assert abs(estimado - oficial) < 10.0


# ----------------------------------------------------- validação BNDES
@pytest.fixture(scope="module")
def val():
    return ind.validacao_bndes().set_index("ano")


class TestValidacaoBndes:
    def test_celulas_publicadas(self, val):
        # README: 2024 8,07 (8,1) / 7,08 (7,1); 2025 7,86 (7,9) / 8,69 (8,7)
        # A célula de 2025 mudou em 16/12/2026: o SGS 4380 (PIB nominal,
        # IBGE) revisou 2025 para cima em 0,62% (soma mensal 12.738.565,6
        # -> 12.817.533,0 R$ mi) e o denominador derrubou a razão de 7,91
        # para 7,86. O Estudo BNDES 67/2026 usava o PIB pré-revisão; o
        # desvio continua dentro da tolerância publicada (<= 0,04 p.p.).
        assert val.loc[2024, "juros_pib_calc"] == pytest.approx(8.07, abs=.005)
        assert val.loc[2024, "juros_pib_bndes"] == pytest.approx(8.1, abs=.05)
        assert val.loc[2024, "ex_swap_calc"] == pytest.approx(7.08, abs=.005)
        assert val.loc[2024, "ex_swap_bndes"] == pytest.approx(7.1, abs=.05)
        assert val.loc[2025, "juros_pib_calc"] == pytest.approx(7.86, abs=.005)
        assert val.loc[2025, "juros_pib_bndes"] == pytest.approx(7.9, abs=.05)
        assert val.loc[2025, "ex_swap_calc"] == pytest.approx(8.69, abs=.005)
        assert val.loc[2025, "ex_swap_bndes"] == pytest.approx(8.7, abs=.05)

    def test_desvio_maximo_dentro_da_tolerancia(self, val):
        # maior desvio observado: 0,04 p.p. (2025 com swap: 7,86 vs 7,9,
        # após a revisão do PIB de 2025 — antes era 8,74 vs 8,7 em 2025
        # ex-swaps); README/app/notebook 00 publicam "≤ 0,04 p.p."
        # (corrigido em 30/11/2026 — antes dizia "≤ 0,03"). Tolerância
        # do teste: 0,05.
        dev_com = (val.juros_pib_calc - val.juros_pib_bndes).abs().max()
        dev_ex = (val.ex_swap_calc - val.ex_swap_bndes).abs().max()
        assert max(dev_com, dev_ex) <= 0.05

    def test_swap_pp_publicado(self, val):
        # swaps +0,98 p.p. (2024) e −0,83 p.p. (2025)
        assert val.loc[2024, "swap_pp_calc"] == pytest.approx(0.98, abs=.005)
        assert val.loc[2025, "swap_pp_calc"] == pytest.approx(-0.83, abs=.005)


# ------------------------------------------- convenção SGS 5727/5793
@pytest.fixture(scope="module")
def piv():
    sgs = pd.read_parquet("dados/processado/sgs.parquet")
    return sgs[sgs.serie.isin(["nominal_pib_12m", "juros_pib_12m",
                               "primario_pib_12m"])].pivot_table(
        index="data", columns="serie", values="valor")


class TestConvencaoSgs:
    def _dez(self, piv, serie, ano):
        return piv.loc[f"{ano}-12-01", serie]

    def test_dez_2020_positivo_deficit(self, piv):
        # convenção: positivo = déficit (janeiro/2021 a série mudou de sinal)
        assert self._dez(piv, "primario_pib_12m", 2020) == pytest.approx(
            9.24, abs=.005)
        assert self._dez(piv, "nominal_pib_12m", 2020) == pytest.approx(
            13.34, abs=.005)

    def test_dez_2021_primario_negativo(self, piv):
        assert self._dez(piv, "primario_pib_12m", 2021) == pytest.approx(
            -0.72, abs=.005)
        assert self._dez(piv, "nominal_pib_12m", 2021) == pytest.approx(
            4.26, abs=.005)

    def test_identidade_nominal_igual_juros_mais_primario(self, piv):
        resid = (piv.nominal_pib_12m - piv.juros_pib_12m
                 - piv.primario_pib_12m).abs()
        # 288 meses (nov/2002 a out/2026): o mês novo da atualização de
        # 16/12/2026 entrou sem quebrar a identidade
        assert resid.notna().sum() == 288
        # resíduo máximo 0,01 p.p. (arredondamento das séries publicadas)
        assert resid.max() <= 0.01 + 1e-6
