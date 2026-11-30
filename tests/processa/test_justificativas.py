"""Fase 3 — testes de `src/processa/justificativas.py` com fixtures sintéticas.

Helpers puros (`_mensal`, `_acum12`) e `metas_anuais()` montada à mão:
a tabela de metas efetivas do CMN (4,50% ±2,00 até 2016; série
descendente 2019–24; 3,00% contínua desde 2025) é a régua de todo o
veredito do artigo — se a meta errar, "acima da meta" erra junto.

O `sgs.parquet` de entrada é sintético (gravado no tmp via `base_tmp`);
nenhum teste lê `dados/` do repositório.
"""
from __future__ import annotations

import pandas as pd
import pytest

from src.extratores import base
from src.processa import justificativas as just

# valores sintéticos de IPCA 12m de dezembro (ano a ano) — plausíveis,
# usados só para exercitar a aritmética de piso/teto/veredito do módulo
DEZ_IPCA = {
    2012: 7.30, 2013: 5.91, 2014: 6.41, 2015: 10.67, 2016: 6.29,
    2017: 2.95, 2018: 3.75, 2019: 4.31, 2020: 4.52, 2021: 10.06,
    2022: 5.79, 2023: 4.62, 2024: 4.83, 2025: 4.90,
}


def _salvar_ipca12(base_tmp, dez: dict[int, float] = DEZ_IPCA,
                   meses_2026: tuple[int, ...] = (1, 2, 3, 4, 5, 6),
                   ipca_2026: float = 4.20):
    """sgs.parquet com a série `ipca_12m`: dezembro de cada ano + 2026."""
    linhas = [(f"{ano}-12-31", v) for ano, v in dez.items()]
    linhas += [(f"2026-{m:02d}-28", ipca_2026) for m in meses_2026]
    sgs = pd.DataFrame({
        "serie": "ipca_12m",
        "data": [pd.Timestamp(d) for d, _ in linhas],
        "valor": [v for _, v in linhas],
    })
    base.salvar_parquet(sgs, "sgs")


# ------------------------------------------------------------------ helpers


class TestMensal:
    def test_ultima_observacao_por_mes(self):
        s = pd.Series(
            [1.0, 2.0, 3.0, 4.0],
            index=pd.to_datetime(
                ["2024-01-05", "2024-01-20", "2024-01-31", "2024-02-10"]))
        m = just._mensal(s)
        assert list(m.index) == [pd.Period("2024-01"), pd.Period("2024-02")]
        assert m.loc[pd.Period("2024-01")] == 3.0  # jan: última (31/01)
        assert m.loc[pd.Period("2024-02")] == 4.0

    def test_ordenado_por_periodo(self):
        s = pd.Series(
            [1.0, 2.0],
            index=pd.to_datetime(["2024-03-31", "2024-01-31"]))
        m = just._mensal(s)
        assert m.index.is_monotonic_increasing


class TestAcum12:
    def test_doze_meses_constantes(self):
        """12 meses a 2% = 1,02^12 − 1 ≈ 26,82% (produto, não soma 24%)."""
        s = pd.Series([2.0] * 12,
                      index=pd.period_range("2024-01", "2024-12", freq="M"))
        r = just._acum12(s)
        assert r.iloc[:11].isna().all()  # janela de 12 ainda não fecha
        assert r.iloc[11] == pytest.approx((1.02 ** 12 - 1) * 100)

    def test_janela_deslizante(self):
        s = pd.Series([1.0] * 24,
                      index=pd.period_range("2023-01", "2024-12", freq="M"))
        r = just._acum12(s)
        assert r.iloc[11] == pytest.approx((1.01 ** 12 - 1) * 100)
        assert r.iloc[23] == pytest.approx((1.01 ** 12 - 1) * 100)
        assert r.iloc[17] == pytest.approx((1.01 ** 12 - 1) * 100)


# ------------------------------------------------------------------- metas


class TestTabelaDeMetas:
    """A régua do CMN em si — os números publicados no histórico."""

    def test_sequencia_das_metas(self):
        m = just.METAS_ANUAIS
        assert m[2016] == (4.50, 2.00)      # até 2016: ±2,00
        assert m[2017] == (4.50, 1.50)      # desde 2017: ±1,50
        assert m[2019] == (4.25, 1.50)
        assert m[2020] == (4.00, 1.50)
        assert m[2021] == (3.75, 1.50)      # Resolução 4.671/2018
        assert m[2022] == (3.50, 1.50)
        assert m[2023] == (3.25, 1.50)
        assert m[2024] == (3.00, 1.50)
        assert m[2025] == (3.00, 1.50)      # meta contínua (5.141/2024)

    def test_cobertura_sem_buracos(self):
        anos = sorted(just.METAS_ANUAIS)
        esperado = list(range(anos[0], anos[-1] + 1))
        assert anos == esperado

    def test_teto_continuo(self):
        assert just.TETO_CONTINUO == pytest.approx(4.50)


class TestMetasAnuais:
    def test_tabela_gerada(self, base_tmp):
        _salvar_ipca12(base_tmp)
        df = just.metas_anuais()
        assert list(df.ano) == list(range(2012, 2027))  # 15 anos
        assert len(df) == df.ano.nunique()

    def test_piso_teto_e_veredito(self, base_tmp):
        _salvar_ipca12(base_tmp)
        df = just.metas_anuais().set_index("ano")

        # 2012: 7,30 contra 4,50 ±2,00 → acima do teto de 6,50
        r = df.loc[2012]
        assert r.meta_pct == 4.50 and r.tolerancia_pp == 2.00
        assert r.piso_pct == 2.50 and r.teto_pct == 6.50
        assert r.ipca_pct == 7.30 and r.acima_teto and not r.dentro
        assert r.desvio_meta_pp == pytest.approx(2.80)
        assert r.desvio_teto_pp == pytest.approx(0.80)

        # 2016: 6,29 dentro da faixa alargada (teto 6,50)
        r = df.loc[2016]
        assert r.dentro and not r.acima_teto and not r.abaixo_piso

        # 2017: 2,95 abaixo do piso de 3,00 (4,50 − 1,50)
        r = df.loc[2017]
        assert r.abaixo_piso and not r.dentro

        # 2023: 4,62 dentro (teto 4,75) · 2024: 4,83 acima (teto 4,50)
        assert df.loc[2023].dentro
        assert df.loc[2024].acima_teto and not df.loc[2024].dentro

    def test_ano_corrente_fechado_falso(self, base_tmp):
        _salvar_ipca12(base_tmp)
        df = just.metas_anuais().set_index("ano")
        assert not df.loc[2026, "fechado"]
        assert df.loc[2026, "mes_referencia"] == "2026-06"  # último disponível
        assert df.loc[2026, "ipca_pct"] == pytest.approx(4.20)
        # anos fechados usam dezembro como referência
        assert df.loc[2024, "mes_referencia"] == "2024-12"
        assert all(df.loc[a, "fechado"] for a in range(2012, 2026))

    def test_dezembro_ausente_levanta(self, base_tmp):
        """Sem dez/2021 não há referência para o ano — falha ruidosa
        em vez de puxar o valor do ano errado."""
        dez = {a: v for a, v in DEZ_IPCA.items() if a != 2021}
        _salvar_ipca12(base_tmp, dez=dez)
        with pytest.raises(ValueError, match="sem referência para 2021"):
            just.metas_anuais()

    def test_ipca_fora_da_faixa_levanta(self, base_tmp):
        dez = {**DEZ_IPCA, 2016: 99.0}
        _salvar_ipca12(base_tmp, dez=dez)
        with pytest.raises(ValueError, match="fora da faixa"):
            just.metas_anuais()
