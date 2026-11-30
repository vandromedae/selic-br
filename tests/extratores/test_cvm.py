"""Fase 5 — extrator CVM (CDA dos fundos) com zip sintético.

O download é simulado: o diretório de cache recebe um ZIP montado aqui
com o bloco `cda_fi_BLC_1` em CSV (;, latin-1) — o formato real do
documento de carteira. Cobre `_descobrir_meses`, o filtro de
"Títulos Públicos", a agregação por fundo × título e os erros ruidosos
(coluna ausente, filtro sem match, bloco ausente).
"""
from __future__ import annotations

import io
import re
import zipfile

import pandas as pd
import pytest
import responses

from src.extratores import cvm

COLUNAS = ["TP_APLIC", "DENOM_SOCIAL", "VL_MERC_POS_FINAL", "TP_TITPUB"]


@pytest.fixture
def cache_tmp(tmp_path, monkeypatch):
    """CACHE do CVM apontando para tmp (nenhum teste toca o repo)."""
    d = tmp_path / "cvm"
    monkeypatch.setattr(cvm, "CACHE", d)
    return d


def _csv_cda(linhas: list[dict], colunas: list[str] | None = None) -> bytes:
    cols = colunas or COLUNAS
    buf = io.StringIO()
    buf.write(";".join(cols) + "\n")
    for linha in linhas:
        buf.write(";".join(str(linha.get(c, "")) for c in cols) + "\n")
    return buf.getvalue().encode("latin-1")


def _zip_cda(linhas: list[dict], *, nome_bloco: str = "cda_fi_BLC_1_202401.csv",
             colunas: list[str] | None = None,
             extra: dict[str, bytes] | None = None) -> bytes:
    raw = io.BytesIO()
    with zipfile.ZipFile(raw, "w") as zf:
        zf.writestr(nome_bloco, _csv_cda(linhas, colunas))
        for nome, corpo in (extra or {}).items():
            zf.writestr(nome, corpo)
    return raw.getvalue()


LINHAS_OK = [
    # fundo A: dois títulos federais + uma ação (fora do filtro)
    {"TP_APLIC": "Títulos Públicos", "DENOM_SOCIAL": "Fundo Alfa",
     "VL_MERC_POS_FINAL": "1500000000", "TP_TITPUB": "NTN-B"},
    {"TP_APLIC": "Títulos Públicos", "DENOM_SOCIAL": "Fundo Alfa",
     "VL_MERC_POS_FINAL": "500000000", "TP_TITPUB": "LFT"},
    {"TP_APLIC": "Ações", "DENOM_SOCIAL": "Fundo Alfa",
     "VL_MERC_POS_FINAL": "9990000000", "TP_TITPUB": ""},
    # fundo B: só NTN-F
    {"TP_APLIC": "Títulos Públicos", "DENOM_SOCIAL": "Fundo Beta",
     "VL_MERC_POS_FINAL": "250000000", "TP_TITPUB": "NTN-F"},
]


# ------------------------------------------------------- _descobrir_meses

class TestDescobrirMeses:
    @responses.activate
    def test_lista_ordenada_e_unica(self):
        html = """
        <a href="cda_fi_202403.zip">março</a>
        <a href="cda_fi_202401.zip">janeiro</a>
        <a href="cda_fi_202403.zip">de novo</a>
        <a href="cda_fi_CONFID_202403.zip">confidencial</a>
        <a href="cda_fi_2023.zip">curto demais</a>
        """
        responses.add(responses.GET, cvm.CVM_CDA, body=html, status=200)
        meses = cvm._descobrir_meses()
        assert meses == ["202401", "202403"]   # sorted + set

    @responses.activate
    def test_erro_http_propaga(self):
        responses.add(responses.GET, cvm.CVM_CDA, status=500)
        with pytest.raises(Exception, match="500"):
            cvm._descobrir_meses()


# ------------------------------------------------------ processar_fundos

class TestProcessarFundosTitulos:
    @responses.activate
    def test_ok_agrega_e_filtra(self, base_tmp, cache_tmp):
        """Agrega por fundo × título em R$ bi, só 'Títulos Públicos',
        com o mês de referência no fim do mês."""
        cache_tmp.mkdir(parents=True, exist_ok=True)
        (cache_tmp / "cda_fi_202401.zip").write_bytes(_zip_cda(LINHAS_OK))
        out = cvm.processar_fundos_titulos("202401")
        df = pd.read_parquet(out)
        assert out.name == "cvm_fundos_titulos.parquet"
        # 3 combinações (a linha de ações foi filtrada)
        assert len(df) == 3
        alfa = df[df.fundo == "Fundo Alfa"].set_index("titulo")
        assert alfa.loc["NTN-B", "valor_bi"] == pytest.approx(1.5)
        assert alfa.loc["LFT", "valor_bi"] == pytest.approx(0.5)
        assert df[df.fundo == "Fundo Beta"].valor_bi.iloc[0] == \
            pytest.approx(0.25)
        assert set(df.mes) == {pd.Timestamp("2024-01-31")}
        # a linha de ações (9,99 bi) não entrou
        assert df.valor_bi.sum() == pytest.approx(2.25)

    @responses.activate
    def test_baixar_ultimo_mes_por_html(self, base_tmp, cache_tmp):
        """baixar() sem mês: descobre pelo índice e baixa o mais recente."""
        html = ('<a href="cda_fi_202401.zip">j</a>'
                '<a href="cda_fi_202405.zip">m</a>')
        responses.add(responses.GET, cvm.CVM_CDA, body=html, status=200)
        responses.add(responses.GET,
                      re.compile(r".*cda_fi_202405\.zip$"),
                      body=_zip_cda(LINHAS_OK), status=200)
        caminho = cvm.baixar()
        assert caminho.name == "cda_fi_202405.zip"
        assert caminho.exists() and caminho.stat().st_size > 0
        # chamadas: índice + zip
        assert len(responses.calls) == 2

    @responses.activate
    def test_coluna_ausente_erro_claro(self, base_tmp, cache_tmp):
        cache_tmp.mkdir(parents=True, exist_ok=True)
        (cache_tmp / "cda_fi_202401.zip").write_bytes(
            _zip_cda(LINHAS_OK,
                     colunas=["TP_APLIC", "DENOM_SOCIAL",
                              "VL_MERC_POS_FINAL"]))
        with pytest.raises(ValueError, match="TP_TITPUB.*ausente"):
            cvm.processar_fundos_titulos("202401")

    @responses.activate
    def test_filtro_sem_match_erro_claro(self, base_tmp, cache_tmp):
        """Classificação da CVM mudou: nenhum 'Títulos Públicos' ->
        erro, não parquet vazio."""
        cache_tmp.mkdir(parents=True, exist_ok=True)
        linhas = [dict(LINHAS_OK[2])]        # só a linha de ações
        (cache_tmp / "cda_fi_202401.zip").write_bytes(_zip_cda(linhas))
        with pytest.raises(ValueError, match="não casou"):
            cvm.processar_fundos_titulos("202401")

    @responses.activate
    def test_bloco_blc1_ausente_erro_claro(self, base_tmp, cache_tmp):
        cache_tmp.mkdir(parents=True, exist_ok=True)
        (cache_tmp / "cda_fi_202401.zip").write_bytes(
            _zip_cda(LINHAS_OK, nome_bloco="cda_fi_CONFID_202401.csv"))
        with pytest.raises(ValueError, match="BLC_1 ausente"):
            cvm.processar_fundos_titulos("202401")
