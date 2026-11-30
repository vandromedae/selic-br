"""Golden tests — valores publicados no README (Fase 4).

Travam com tolerância os números que aparecem no artigo: se uma
regeneração de dados ou uma mudança de código mover algum deles, a
suíte falha antes de o número virar falso no Substack.

Números do README só mudam com aprovação explícita — ver TESTES_PLANO.md.
"""
from __future__ import annotations

import pandas as pd
import pytest

from src.processa import indicadores as ind

pytestmark = pytest.mark.golden


# --------------------------------------- juros apropriados (RMD 2.9)
@pytest.fixture(scope="module")
def fat():
    return ind.fatores_anuais().set_index("ano")


@pytest.fixture(scope="module")
def juros():
    return ind.juros_anuais().set_index("ano")


class TestJurosApropriados:
    def test_2025_sao_880_bi(self, fat):
        # "em 2025, a DPF apropriou R$ 880 bi em juros"
        assert fat.loc[2025, "juros_apropriados_mi"] / 1000 == pytest.approx(
            880.0, abs=0.5)

    def test_acumulado_2012_a_2025(self, fat, juros):
        # R$ 5,977 tri de juros sobre R$ 6,769 tri de aumento da dívida
        m = fat.join(juros[["pib_mi"]], how="inner")
        m = m[(m.index >= 2012) & (m.index <= 2025)]
        s_jur = m.juros_apropriados_mi.sum() / 1e6
        s_var = m.variacao_mi.sum() / 1e6
        s_pib = m.pib_mi.sum() / 1e6
        assert s_jur == pytest.approx(5.977, abs=0.01)   # R$ tri
        assert s_var == pytest.approx(6.769, abs=0.01)   # R$ tri
        # 88,3% do aumento da dívida; 5,37% do PIB acumulado
        assert 100 * s_jur / s_var == pytest.approx(88.3, abs=0.2)
        assert 100 * s_jur / s_pib == pytest.approx(5.37, abs=0.05)

    def test_share_dos_juros_no_aumento_de_2025(self, fat):
        r = fat.loc[2025]
        assert 100 * r.juros_apropriados_mi / r.variacao_mi == pytest.approx(
            66.7, abs=0.2)


# ------------------------------------------- quem detém o estoque (2.7)
@pytest.fixture(scope="module")
def set26():
    det = pd.read_parquet("dados/processado/rmd_detentores.parquet")
    last = det[det.data == det.data.max()]
    return last.set_index("detentor").participacao * 100


class TestDetentores:
    def test_data_base_set_2026(self, set26):
        det = pd.read_parquet("dados/processado/rmd_detentores.parquet")
        assert det.data.max() == pd.Timestamp("2026-09-30")

    def test_sistema_financeiro_57_5(self, set26):
        # BC = Instituições Financeiras + Fundos + Seguradoras (README)
        sf = (set26["Instituições Financeiras"] + set26["Fundos de Investimento"]
              + set26["Seguradoras"])
        assert sf == pytest.approx(57.5, abs=0.1)

    def test_demais_grupos_publicados(self, set26):
        assert set26["Previdência"] == pytest.approx(22.4, abs=0.1)
        assert set26["Não-residentes"] == pytest.approx(9.6, abs=0.1)
        assert set26["Tesouro Direto"] == pytest.approx(3.1, abs=0.1)


# ------------------------------------- janela de Selic, meta e IPCA
@pytest.fixture(scope="module")
def sgs():
    return pd.read_parquet("dados/processado/sgs.parquet")


class TestJanelaMonetaria:
    def test_selic_dez_2025_em_15_e_primeiro_corte_marco_2026(self, sgs):
        sel = sgs[sgs.serie == "meta_selic_copom"].copy()
        sel["data"] = pd.to_datetime(sel.data)
        dez25 = sel[sel.data <= "2025-12-31"].valor.iloc[-1]
        assert dez25 == pytest.approx(15.00, abs=.005)
        queda = sel[(sel.data > "2025-12-31") & (sel.valor < 15)]
        assert queda.data.min() == pd.Timestamp("2026-03-19")

    def test_meta_inflacao_45_para_30(self):
        meta = ind.meta_inflacao()
        assert float(meta.loc["2024-12-31"]) == pytest.approx(4.5)
        assert float(meta.loc["2025-01-31"]) == pytest.approx(3.0)

    def test_ipca_2025_fechou_em_4_26(self, sgs):
        ipca = sgs[sgs.serie == "ipca_12m"].copy()
        ipca["data"] = pd.to_datetime(ipca.data)
        dez25 = ipca[(ipca.data.dt.year == 2025)
                     & (ipca.data.dt.month == 12)].valor.iloc[0]
        assert dez25 == pytest.approx(4.26, abs=.005)


# ------------------------------------------------ expoentes externos
class TestExpoentesExternos:
    def test_ntn_f_nao_residentes_40_2_em_set_2026(self):
        dt = pd.read_parquet("dados/processado/rmd_detentores_titulo.parquet")
        ntnf = dt[(dt.detentor == "Não-residente")
                  & (dt.titulo == "NTN-F")].sort_values("data")
        assert ntnf.data.iloc[-1] == pd.Timestamp("2026-09-30")
        assert float(ntnf.participacao.iloc[-1]) * 100 == pytest.approx(
            40.2, abs=0.1)

    def test_focus_selic_2027(self):
        # Última mediana versionada (13/11/2026): 12,78% — o README L463
        # e a linha de status em documentos.py dizem "13,04%" (valor
        # antigo, divergência conhecida; não alterar sem aprovação).
        foc = pd.read_parquet("dados/processado/focus_anuais.parquet")
        fsel = foc[(foc.indicador == "Selic") & (foc.data_referencia == 2027)
                   & (foc.base_calculo == 0)].sort_values("data_pesquisa")
        assert fsel.data_pesquisa.iloc[-1] == pd.Timestamp("2026-11-13")
        assert float(fsel.media.iloc[-1]) == pytest.approx(12.78, abs=.01)
