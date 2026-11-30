"""Fase 3 — testes de `src/processa/indicadores.py` com fixtures sintéticas.

Nenhum teste lê `dados/` do repositório: os parquets de entrada (SGS,
fbcf) são montados à mão e gravados no tmp pelo fixture `base_tmp`
(`base.PROCESSADO` redirecionado). O foco é a disciplina de falha
ruidosa: série ausente, buraco na cobertura e calendários divergentes
precisam levantar `ValueError`, nunca virar NaN silencioso.

Fronteira da meta de inflação (4,5% até 2024 → 3,0% desde 2025) é
travada aqui — é o parâmetro que define "acima da meta" em todo o artigo.
"""
from __future__ import annotations

import pandas as pd
import pytest

from src.extratores import base
from src.processa import indicadores as ind


def _sgs(series: dict[str, list]) -> pd.DataFrame:
    """Monta um sgs.parquet sintético: {nome: [(data, valor), ...]}."""
    linhas = [
        {"serie": nome, "data": pd.Timestamp(d), "valor": v}
        for nome, itens in series.items()
        for d, v in itens
    ]
    return pd.DataFrame(linhas)


# ------------------------------------------------------------------ validação


class TestExigirColunas:
    def test_passa_quando_tudo_presente(self):
        df = pd.DataFrame({"a": [1], "b": [2]})
        ind._exigir_colunas(df, ["a", "b"], "x.parquet")  # não levanta

    def test_falta_de_coluna_levanta_com_lista(self):
        df = pd.DataFrame({"a": [1]})
        with pytest.raises(ValueError, match="colunas ausentes.*'b'"):
            ind._exigir_colunas(df, ["a", "b"], "x.parquet")


class TestSgsSerie:
    def test_fatia_a_serie_certa(self):
        sgs = _sgs({"ipca_12m": [("2024-01-31", 4.0), ("2024-02-29", 4.5)],
                    "outro": [("2024-01-31", 1.0)]})
        d = ind._sgs_serie(sgs, "ipca_12m")
        assert len(d) == 2 and set(d.valor) == {4.0, 4.5}

    def test_serie_ausente_levanta_com_disponiveis(self):
        """Série ausente viraria coluna de NaN no resample — falha
        silenciosa, o pior tipo para série analítica."""
        sgs = _sgs({"ipca_12m": [("2024-01-31", 4.0)]})
        with pytest.raises(ValueError, match="ausente.*ipca_12m"):
            ind._sgs_serie(sgs, "selic_meta")

    def test_colunas_erradas_levanta(self):
        sgs = pd.DataFrame({"serie": ["a"], "valor": [1.0]})
        with pytest.raises(ValueError, match="colunas ausentes"):
            ind._sgs_serie(sgs, "a")


class TestCoberturaAnual:
    def test_cobertura_completa_passa(self):
        df = pd.DataFrame({"ano": [2002, 2003, 2004]})
        ind._exigir_cobertura_anual(df, 2002, "ok")  # não levanta

    def test_vazia_levanta(self):
        with pytest.raises(ValueError, match="saiu vazia"):
            ind._exigir_cobertura_anual(pd.DataFrame({"ano": []}), 2002, "x")

    def test_recuo_de_cobertura_levanta(self):
        """Série começando depois do esperado = dado novo sumiu no meio."""
        df = pd.DataFrame({"ano": [2005, 2006]})
        with pytest.raises(ValueError, match="cobertura recuou.*2005"):
            ind._exigir_cobertura_anual(df, 2002, "x")

    def test_buraco_na_sequencia_levanta(self):
        df = pd.DataFrame({"ano": [2002, 2003, 2005]})
        with pytest.raises(ValueError, match=r"anos faltando.*2004"):
            ind._exigir_cobertura_anual(df, 2002, "x")


# ---------------------------------------------------- meta de inflação (fronteira)


@pytest.fixture
def macro_tmp(base_tmp):
    """sgs + desemprego + focus sintéticos cobrindo a fronteira 2024/2025."""
    meses = pd.date_range("2024-06-30", "2025-06-30", freq="ME")
    sgs = pd.concat([
        pd.DataFrame({"serie": nome, "data": meses, "valor": valor})
        for nome, valor in [
            ("meta_selic_copom", 10.50),
            ("ipca_12m", 4.00),
            ("ibcbr_dessaz", 100.0),
            ("selic_mensal_anualizada", 10.50),
        ]
    ], ignore_index=True)
    base.salvar_parquet(sgs, "sgs")
    base.salvar_parquet(
        pd.DataFrame({"data": meses, "taxa_pct": 6.5}), "desemprego")
    base.salvar_parquet(
        pd.DataFrame({"data_pesquisa": meses, "suavizada": "N",
                      "base_calculo": 0, "media": 3.5}),
        "focus_inflacao12m")
    return meses


class TestMetaInflacao:
    def test_fronteira_2024_2025(self, base_tmp, macro_tmp):
        meta = ind.meta_inflacao()
        assert meta.name == "meta"
        # dez/2024 ainda é 4,5; jan/2025 já é 3,0 (mês-da-virada)
        assert meta.loc[pd.Timestamp("2024-12-31")] == ind.META_ATE_2024
        assert meta.loc[pd.Timestamp("2025-01-31")] == ind.META_DESDE_2025

    def test_todos_os_meses_antes_depois(self, base_tmp, macro_tmp):
        meta = ind.meta_inflacao()
        antes = meta[meta.index < "2025-01-01"]
        depois = meta[meta.index >= "2025-01-01"]
        assert not antes.empty and not depois.empty
        assert (antes == 4.5).all()
        assert (depois == 3.0).all()
        # a virada acontece EXATAMENTE entre dez/2024 e jan/2025
        assert antes.index.max() == pd.Timestamp("2024-12-31")
        assert depois.index.min() == pd.Timestamp("2025-01-31")

    def test_macro_mensal_tem_colunas_esperadas(self, base_tmp, macro_tmp):
        m = ind.macro_mensal()
        for col in ("selic_meta", "selic_mensal", "ipca_12m",
                    "focus_ipca_12m", "ibcbr_var12m", "desemprego"):
            assert col in m.columns
        assert m.index.min() == pd.Timestamp("2024-06-30")

    def test_selic_real_mensal_convencao_subtrativa(self, base_tmp, macro_tmp):
        """Convenção principal = subtração simples (a régua do artigo);
        Fisher é a aproximação de 1ª ordem — perto, mas não idêntico."""
        r = ind.selic_real_mensal()
        assert r["juro_real_ex_post"].iloc[-1] == pytest.approx(
            r["selic_mensal"].iloc[-1] - r["ipca_12m"].iloc[-1])
        assert r["juro_real_ex_ante"].iloc[-1] == pytest.approx(
            r["selic_mensal"].iloc[-1] - r["focus_ipca_12m"].iloc[-1])
        assert r["juro_real_ex_post_fisher"].iloc[-1] == pytest.approx(
            r["juro_real_ex_post"].iloc[-1], abs=0.5)


# ------------------------------------------------------- juros × primário


class TestJurosPrimario12m:
    def _salvar(self, base_tmp, datas_juros, datas_prim):
        sgs = pd.concat([
            pd.DataFrame({"serie": "juros_pib_12m", "data": datas_juros,
                          "valor": 3.0}),
            pd.DataFrame({"serie": "primario_pib_12m", "data": datas_prim,
                          "valor": -1.0}),
        ], ignore_index=True)
        base.salvar_parquet(sgs, "sgs")

    def test_mesmo_calendario_concatena(self, base_tmp):
        datas = pd.date_range("2024-01-31", "2024-06-30", freq="ME")
        self._salvar(base_tmp, datas, datas)
        df = ind.juros_primario_12m()
        assert list(df.columns) == ["juros_pib_12m", "primario_pib_12m"]
        assert len(df) == 6
        assert not df.isna().any().any()

    def test_calendarios_divergentes_levanta(self, base_tmp):
        """Uma série com data a menos: o concat ficaria com NaN na cara —
        ValueError antes de poluir a análise."""
        comum = pd.date_range("2024-01-31", "2024-06-30", freq="ME")
        self._salvar(base_tmp, comum, comum[:-1])
        with pytest.raises(ValueError, match="calendários divergentes"):
            ind.juros_primario_12m()


# ------------------------------------------------------- crescimento do PIB


def _salvar_fbcf(base_tmp, inicio: str = "2002-03-31",
                 setores: tuple[str, ...] = ("PIB a preços de mercado",)):
    datas = pd.date_range(inicio, periods=96, freq="QE")
    partes = [
        pd.DataFrame({"setor": s, "data": datas,
                      "indice": [100.0 + i for i in range(len(datas))]})
        for s in setores
    ]
    base.salvar_parquet(pd.concat(partes, ignore_index=True), "fbcf")


class TestCrescimentoPibReal:
    def test_variacao_anual_sobre_indice(self, base_tmp):
        _salvar_fbcf(base_tmp)
        s = ind.crescimento_pib_real()
        # 2002 é a base (pct_change sem ano anterior → NaN)
        assert pd.isna(s.loc[2002])
        # índice linear 100+i: 2002 = média 101,5; 2003 = média 105,5
        assert s.loc[2003] == pytest.approx((105.5 / 101.5 - 1) * 100)

    def test_setor_ausente_levanta(self, base_tmp):
        _salvar_fbcf(base_tmp, setores=("Consumo das famílias",))
        with pytest.raises(ValueError, match="setor.*ausente"):
            ind.crescimento_pib_real()

    def test_cobertura_recuada_levanta(self, base_tmp):
        _salvar_fbcf(base_tmp, inicio="2003-03-31")
        with pytest.raises(ValueError, match="cobertura recuou"):
            ind.crescimento_pib_real()
