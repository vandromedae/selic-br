"""Fase 5 — extrator IBGE/SIDRA com payload simulado.

Cobre `_valor`, `_data_trimestre`/`_data_mes`, `_nivel_ipca` e os
processadores com payloads pequenos gerados aqui. Regressão travada:
os três processadores faziam `sort_values` ANTES do check de payload
vazio — `df` sem colunas dava KeyError mascarando o problema.
"""
from __future__ import annotations

import pandas as pd
import pytest
import responses

from src.extratores import ibge

RE_SIDRA = r"https://apisidra\.ibge\.gov\.br/.*"


# ------------------------------------------------------------ helpers puros

class TestValor:
    @pytest.mark.parametrize("marca", ["-", "...", "..", "X", "", None])
    def test_marcas_de_na_nao_sao_numero(self, marca):
        assert ibge._valor({"V": marca}) is None

    @pytest.mark.parametrize("texto,esperado", [
        ("6,5", 6.5),        # vírgula decimal (formato SIDRA)
        ("6.5", 6.5),
        ("0", 0.0),
        ("1234,56", 1234.56),
    ])
    def test_converte_para_float(self, texto, esperado):
        assert ibge._valor({"V": texto}) == pytest.approx(esperado)

    def test_sem_chave_v_e_none(self):
        assert ibge._valor({}) is None


class TestDataTrimestre:
    def test_fim_do_trimestre(self):
        assert (ibge._data_trimestre("202602")
                == pd.Timestamp("2026-06-30"))
        assert (ibge._data_trimestre("20121")
                == pd.Timestamp("2012-03-31"))

    @pytest.mark.parametrize("periodo", ["202605", "202600", "20269"])
    def test_trimestre_invalido(self, periodo):
        with pytest.raises(ValueError, match="trimestral inválido"):
            ibge._data_trimestre(periodo)


class TestDataMes:
    def test_fim_do_mes(self):
        assert ibge._data_mes("202602") == pd.Timestamp("2026-02-28")
        assert ibge._data_mes("202402") == pd.Timestamp("2024-02-29")

    @pytest.mark.parametrize("periodo", ["20261", "202613", "202600"])
    def test_mes_invalido(self, periodo):
        with pytest.raises(ValueError, match="mensal inválido"):
            ibge._data_mes(periodo)


class TestNivelIpca:
    def test_classifica(self):
        assert ibge._nivel_ipca("Índice geral") == "total"
        assert ibge._nivel_ipca("1. Alimentação e bebidas") == "grupo"
        assert ibge._nivel_ipca("11.1 Arroz") == "subgrupo"
        assert ibge._nivel_ipca("qualquer coisa") == "outro"


# ------------------------------------------------------------ desemprego

def _payload_desemprego() -> list[dict]:
    return [
        {"id": "header", "D3C": "Nome da série"},   # 1ª linha = cabeçalho
        {"D3C": "202603", "D3N": "Março 2026", "V": "6,5"},
        {"D3C": "202512", "D3N": "Dezembro 2025", "V": "6,2"},
        {"D3C": "202509", "D3N": "Setembro 2025", "V": ".."},   # descarta
        {"D3C": "", "D3N": "sem período", "V": "7,0"},          # descarta
    ]


class TestProcessarDesemprego:
    @responses.activate
    def test_ok_ordenado_e_com_unidade(self, base_tmp):
        responses.add(responses.GET, ibge.SIDRA,
                      json=_payload_desemprego(), status=200)
        out = ibge.processar()
        df = pd.read_parquet(out)
        assert out.name == "desemprego.parquet"
        assert len(df) == 2                      # ".." e "" descartados
        assert df.data.tolist() == [pd.Timestamp("2025-12-31"),
                                    pd.Timestamp("2026-03-31")]
        assert df.taxa_pct.tolist() == [6.2, 6.5]
        assert set(df.unidade) == {"% (3 meses móveis)"}

    @responses.activate
    def test_payload_vazio_erro_claro(self, base_tmp):
        """Regressão: sort_values antes do check de vazio dava KeyError
        ('data') em vez de ValueError com mensagem."""
        responses.add(responses.GET, ibge.SIDRA,
                      json=[{"id": "header"}], status=200)
        with pytest.raises(ValueError, match="nenhuma linha"):
            ibge.processar()


# ------------------------------------------------------- mercado de trabalho

TRIM = {1: "0331", 2: "0630", 3: "0930", 4: "1231"}


def _payload_mercado(incluir_dup: bool = False) -> list[dict]:
    """2012Q1–2025Q4 × 4 variáveis (informalidade desde 2015Q4)."""
    linhas = [{"id": "header"}]
    primeira_dup = True
    for ano in range(2012, 2026):
        for tri in (1, 2, 3, 4):
            periodo = f"{ano}{tri:02d}"
            for cod in ibge.VARIAVEIS_TRABALHO:
                if cod == "12466" and (ano, tri) < (2015, 4):
                    continue  # informalidade só publicada desde 2015Q4
                valor = "80.000" if cod == "4090" else "55,00"
                linha = {"D2C": cod, "D3C": periodo,
                         "D3N": f"{tri}º tri {ano}", "V": valor,
                         "MN": "unidade"}
                linhas.append(linha)
                if incluir_dup and primeira_dup:
                    linhas.append(dict(linha))
                    primeira_dup = False
    return linhas


class TestProcessarMercadoTrabalho:
    @pytest.fixture
    def payload_ok(self, monkeypatch):
        monkeypatch.setattr(ibge, "_get",
                            lambda _url: _payload_mercado())

    def test_ok(self, base_tmp, payload_ok):
        out = ibge.processar_mercado_trabalho()
        df = pd.read_parquet(out)
        assert out.name == "mercado_trabalho.parquet"
        assert set(df.variavel) == {"ocupados_mil", "participacao_pct",
                                    "nivel_ocupacao_pct",
                                    "informalidade_pct"}
        assert df.data.min() == pd.Timestamp("2012-03-31")
        assert df.data.max() == pd.Timestamp("2025-12-31")
        # 56 trimestres × 3 variáveis + 41 da informalidade
        assert len(df) == 56 * 3 + 41
        assert df[df.variavel == "ocupados_mil"].valor.min() > 0

    def test_payload_vazio_erro_claro(self, base_tmp, monkeypatch):
        """Regressão: o sort_values ('variavel', 'data') antes do check
        de vazio dava KeyError em vez de ValueError."""
        monkeypatch.setattr(ibge, "_get", lambda _url: [{"id": "header"}])
        with pytest.raises(ValueError, match="nenhuma linha"):
            ibge.processar_mercado_trabalho()

    def test_duplicata_erro_claro(self, base_tmp, monkeypatch):
        monkeypatch.setattr(ibge, "_get",
                            lambda _url: _payload_mercado(incluir_dup=True))
        with pytest.raises(ValueError, match="duplicados"):
            ibge.processar_mercado_trabalho()


# ------------------------------------------------------------- ipca_grupos

class TestProcessarIpcaGrupos:
    def test_payload_vazio_erro_claro(self, base_tmp, monkeypatch):
        """Regressão: sort_values antes do check de vazio dava KeyError
        ('data') — o check foi movido para antes do sort."""
        monkeypatch.setattr(ibge, "_get", lambda _url: [{"id": "header"}])
        with pytest.raises(ValueError, match="nenhuma linha"):
            ibge.processar_ipca_grupos()
