"""Fase 5 — parse dos anexos RMD/Tesouro com anexo sintético mínimo.

Nenhum XLSX real é lido: os layouts largos (cabeçalho de meses `jan/24`,
pares valor/share, blocos por título) são montados em tmp e passados
pelos helpers de melt. O download do CKAN é simulado com `responses`.
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd
import pytest
import responses

from src.extratores import rmd, tesouro


# ------------------------------------------------------------------ helpers

def _df_largo_rmd() -> pd.DataFrame:
    """Layout do RMD: label em col0, meses `jan/24` a partir da linha 2."""
    return pd.DataFrame([
        ["Custo médio da dívida", np.nan, np.nan, np.nan, np.nan, np.nan,
         np.nan],
        ["Nota de rodapé qualquer", np.nan, np.nan, np.nan, np.nan, np.nan,
         np.nan],
        [np.nan, "jan/24", "fev/24", "mar/24", "abr/24", "mai/24",
         "jun/24"],
        ["DPF estoque 12m", 10.1, 10.2, "N/D", np.nan, 10.5, 10.6],
        ["Emissões 12m", 8.0, 8.1, 8.2, 8.3, 8.4, 8.5],
    ])


def _gravar_xlsx(caminho, sheets: dict) -> None:
    with pd.ExcelWriter(caminho, engine="openpyxl") as w:
        for nome, linhas in sheets.items():
            pd.DataFrame(linhas).to_excel(w, sheet_name=nome, header=False,
                                          index=False)


# ------------------------------------------------------------- RMD: melts

class TestMelteLargoRmd:
    def test_meses_viram_linhas_longas(self):
        df = rmd._melte_largo(_df_largo_rmd())
        # linha 2 = cabeçalho; DPF: 4 valores (N/D e NaN descartados);
        # Emissões: 6 valores -> 10 linhas
        assert len(df) == 10
        assert set(df.indicador) == {"DPF estoque 12m", "Emissões 12m"}
        # "N/D" e NaN não viram linha
        dpf = df[df.indicador == "DPF estoque 12m"].set_index("data")
        assert len(dpf) == 4
        assert dpf.loc[pd.Timestamp("2024-01-31"), "valor"] == 10.1
        assert pd.Timestamp("2024-03-31") not in dpf.index
        # datas normalizadas para o fim do mês
        assert (df.data.dt.is_month_end).all()

    def test_cabecalho_ausente_falha_ruidoso(self):
        bruto = pd.DataFrame([["rótulo", 1.0], [np.nan, 2.0]])
        with pytest.raises(ValueError, match="cabeçalho de meses"):
            rmd._melte_largo(bruto)


class TestMelteParesRmd:
    def _df(self) -> pd.DataFrame:
        linhas = [[np.nan] * 5] * 4 + [
            [np.nan, "Inst. Financeiras", np.nan, "Fundos", np.nan],
            [pd.Timestamp("2026-01-31"), 100.5, 0.60, 50.2, 0.30],
            [pd.Timestamp("2026-02-28"), 101.0, 0.61, 51.0, 0.31],
            ["total", 1.0, 0.1, 2.0, 0.2],      # data inválida: pula
            [np.nan, 1.0, 0.1, 2.0, 0.2],       # linha em branco: pula
            ["2018-03-31", 900.0, 0.55, 400.0, 0.45],  # data como string
        ]
        return pd.DataFrame(linhas)

    def test_pares_valor_share(self):
        df = rmd._melte_pares(self._df())
        # 3 datas válidas × 2 grupos
        assert len(df) == 6
        assert set(df.grupo) == {"Inst. Financeiras", "Fundos"}
        jan = df[(df.data == pd.Timestamp("2026-01-31"))
                 & (df.grupo == "Fundos")].iloc[0]
        assert jan.valor_bi == 50.2 and jan.participacao == 0.30
        # string de data normalizada para fim de mês
        mar = df[df.data == pd.Timestamp("2018-03-31")]
        assert len(mar) == 2


class TestDataMista:
    def test_timestamp_vai_para_fim_do_mes(self):
        assert (rmd._data_mista(pd.Timestamp("2026-07-15"))
                == pd.Timestamp("2026-07-31"))

    def test_string_com_asterisco(self):
        assert rmd._data_mista("mar/18*") == pd.Timestamp("2018-03-31")

    def test_string_sem_asterisco(self):
        assert rmd._data_mista("dez/99") == pd.Timestamp("1999-12-31")

    def test_string_invalida_retorna_none(self):
        assert rmd._data_mista("total") is None


# --------------------------------------------------- RMD: processamentos

class TestProcessarRmd:
    def test_custo_medio_tres_abas(self, base_tmp, tmp_path, monkeypatch):
        cab = [np.nan, "jan/24", "fev/24", "mar/24", "abr/24", "mai/24",
               "jun/24"]
        corpo = ["DPF", 10.1, 10.2, 10.3, 10.4, 10.5, 10.6]
        anexo = tmp_path / "anexo.xlsx"
        _gravar_xlsx(anexo, {"4.1": [cab, corpo], "4.2": [cab, corpo],
                             "4.3": [cab, corpo]})
        monkeypatch.setattr(rmd, "XLSX_CACHE", anexo)
        out = rmd.processar_custo_medio()
        df = pd.read_parquet(out)
        assert set(df.tabela) == {"estoque mensal", "estoque 12m",
                                  "emissões 12m"}
        assert set(df.unidade) == {"% a.a."}
        assert len(df) == 18          # 3 abas × 6 meses
        assert (df.data.dt.is_month_end).all()

    def test_custo_medio_sem_abas_reconhecidas(self, base_tmp, tmp_path,
                                               monkeypatch, capsys):
        anexo = tmp_path / "anexo.xlsx"
        _gravar_xlsx(anexo, {"2.7": [["sem cabeçalho de meses", 1.0]]})
        monkeypatch.setattr(rmd, "XLSX_CACHE", anexo)
        out = rmd.processar_custo_medio()
        df = pd.read_parquet(out)
        assert df.empty and list(df.columns) == [
            "escopo", "data", "taxa_pct_aa", "tabela", "unidade"]
        assert "aviso: nenhuma aba" in capsys.readouterr().out

    def test_detentores_2_7_remove_nota_de_rodape(self, base_tmp, tmp_path,
                                                  monkeypatch):
        anexo = tmp_path / "anexo.xlsx"
        linhas = [[np.nan] * 5] * 4 + [
            [np.nan, "Inst. Financeiras", np.nan, "Previdência 3", np.nan],
            [pd.Timestamp("2026-01-31"), 100.5, 0.60, 50.2, 0.30],
            [pd.Timestamp("2026-02-28"), 101.0, 0.61, 51.0, 0.31],
        ]
        _gravar_xlsx(anexo, {"2.7": linhas})
        monkeypatch.setattr(rmd, "XLSX_CACHE", anexo)
        out = rmd.processar_detentores()
        df = pd.read_parquet(out)
        assert set(df.detentor) == {"Inst. Financeiras", "Previdência"}
        assert len(df) == 4
        assert set(df.unidade) == {"R$ bilhões (estoque DPMFi em mercado)"}

    @staticmethod
    def _abas_28(n_datas: int) -> list:
        """Bloco LFT do anexo 2.8 (17 colunas: o layout real tem ≥16).

        As colunas 5–16 precisam de valor em alguma linha: o round-trip
        do XLSX descarta colunas inteiramente NaN e `grupos` percorre
        `range(1, 17, 2)`.
        """
        linhas = [[np.nan] * 17,                        # lixo (não é bloco)
                  ["LFT"] + [np.nan] * 16,              # rótulo do bloco
                  [np.nan, "Inst. Financeiras", np.nan, "Fundos"]
                  + [np.nan] * 13]                      # cabeçalho 'Inst'
        for k in range(n_datas):
            d = (pd.Timestamp(2015 + k // 12, k % 12 + 1, 1)
                 + pd.offsets.MonthEnd(0))
            linhas.append([d, 100.0 + k, 0.55, 400.0 + k, 0.45]
                          + [0.0] * 12)
        return linhas

    def test_detentores_titulo_2_8(self, base_tmp, tmp_path, monkeypatch):
        anexo = tmp_path / "anexo.xlsx"
        _gravar_xlsx(anexo, {"2.8": self._abas_28(120)})
        monkeypatch.setattr(rmd, "XLSX_CACHE", anexo)
        out = rmd.processar_detentores_titulo()
        df = pd.read_parquet(out)
        assert set(df.titulo) == {"LFT"}
        assert set(df.detentor) == {"Inst. Financeiras", "Fundos"}
        assert len(df) == 240                     # 120 datas × 2 grupos
        assert df.groupby(["titulo", "detentor"]).size().min() == 120

    def test_detentores_titulo_serie_curta_falha(self, base_tmp, tmp_path,
                                                 monkeypatch):
        anexo = tmp_path / "anexo.xlsx"
        _gravar_xlsx(anexo, {"2.8": self._abas_28(10)})
        monkeypatch.setattr(rmd, "XLSX_CACHE", anexo)
        with pytest.raises(ValueError, match="curta demais"):
            rmd.processar_detentores_titulo()

    def test_detentores_titulo_sem_bloco_falha(self, base_tmp, tmp_path,
                                               monkeypatch):
        anexo = tmp_path / "anexo.xlsx"
        # col0 numérico: nenhum rótulo de bloco (e as colunas existem no
        # round-trip do XLSX)
        _gravar_xlsx(anexo, {"2.8": [[0.0] * 17] * 5})
        monkeypatch.setattr(rmd, "XLSX_CACHE", anexo)
        with pytest.raises(ValueError, match="nenhum registro"):
            rmd.processar_detentores_titulo()


# ---------------------------------------------------------- Tesouro: parse

def _xlsx_fatores(caminho) -> None:
    linhas = [
        ["Anexo 2.9 — Fatores de variação da Dívida Pública Federal"]
        + [np.nan] * 7,
        # o ano vem como STRING no anexo real (viraria 2024.0 float no
        # round-trip e não casaria com RE_ANO)
        [np.nan, "Jan/24", "Fev/24", "Mar/24", "Abr/24", "Mai/24",
         "Jun/24", "2024"],
        ["Juros apropriados", 100.1, 101.2, 102.3, 103.4, 104.5, 105.6,
         1250.0],
        ["Variação do estoque", 50.0, 51.0, 52.0, 53.0, 54.0, 55.0, 640.0],
        # células de texto na coluna anual: sem elas o pandas lê a coluna
        # como float64 e o cabeçalho "2024" vira 2024.0 (RE_ANO não casa).
        # As três linhas são notas de rodapé — descartadas pelo parse.
        ["¹ Fonte: STN", 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, "n/d"],
        ["2 Nota metodológica", 2.0, 2.0, 2.0, 2.0, 2.0, 2.0, "n/d"],
        ["OBS: revisão", 3.0, 3.0, 3.0, 3.0, 3.0, 3.0, "n/d"],
    ]
    _gravar_xlsx(caminho, {"Sheet1": linhas})


class TestMelteAnexoTesouro:
    def test_mensal_e_anual_com_notas_descartadas(self, tmp_path):
        p = tmp_path / "fatores.xlsx"
        _xlsx_fatores(p)
        df = tesouro._melte_anexo(p)
        jur = df[df.indicador == "Juros apropriados"]
        assert len(jur) == 7                # 6 mensais + 1 anual
        mensal = jur[jur.periodo == "mensal"]
        assert mensal.data.tolist() == [
            pd.Timestamp("2024-01-31"), pd.Timestamp("2024-02-29"),
            pd.Timestamp("2024-03-31"), pd.Timestamp("2024-04-30"),
            pd.Timestamp("2024-05-31"), pd.Timestamp("2024-06-30")]
        anual = jur[jur.periodo == "anual"].iloc[0]
        assert anual.data == pd.Timestamp("2024-12-31")
        assert anual.valor == 1250.0
        # notas de rodapé nunca viram indicador
        assert not df.indicador.str.startswith(("¹", "2 ", "OBS")).any()
        assert set(df.indicador) == {"Juros apropriados",
                                     "Variação do estoque"}

    def test_sem_cabecalho_falha_ruidoso(self, tmp_path):
        p = tmp_path / "quebrado.xlsx"
        _gravar_xlsx(p, {"Sheet1": [["rótulo", 1.0], [np.nan, 2.0]]})
        with pytest.raises(ValueError, match="cabeçalho de meses"):
            tesouro._melte_anexo(p)


class TestProcessarTesouro:
    def test_processar_fatores(self, base_tmp, tmp_path, monkeypatch):
        bruto = tmp_path / "dados" / "bruto"
        (bruto / "tesouro").mkdir(parents=True)
        _xlsx_fatores(bruto / "tesouro" / "fatores.xlsx")
        monkeypatch.setattr(tesouro, "BRUTO", bruto)
        out = tesouro.processar_fatores()
        df = pd.read_parquet(out)
        assert out.name == "tesouro_fatores.parquet"
        assert list(df.columns) == ["fator", "data", "periodo", "valor_mi",
                                    "unidade"]
        assert set(df.unidade) == {"R$ milhões"}
        assert len(df) == 14                 # 2 fatores × (6 m + 1 a)

    def test_processar_estoque_csv_agrega_por_mes_classe(self, base_tmp,
                                                         tmp_path,
                                                         monkeypatch):
        bruto = tmp_path / "dados" / "bruto"
        (bruto / "tesouro").mkdir(parents=True)
        csv = bruto / "tesouro" / "estoque.csv"
        csv.write_text(
            "Titulo/Contrato;Vencimento do Titulo/Contrato;Valor do Estoque;"
            "Quantidade do Estoque;Mes do Estoque;Classe da Carteira;"
            "Tipo de Divida\n"
            "NTN-F 010129;01/01/2029;1.234,56;100,00;01/2026;Mercado;"
            "Dívida Interna\n"
            "NTN-B 050330;15/05/2035;2.000,00;50,00;01/2026;Mercado;"
            "Dívida Interna\n"
            "NTN-F 010129;01/01/2029;1.500,00;120,00;02/2026;Mercado;"
            "Dívida Interna\n",
            encoding="utf-8")
        monkeypatch.setattr(tesouro, "BRUTO", bruto)
        out = tesouro.processar_estoque_csv()
        df = pd.read_parquet(out)
        jan = df[df.data == pd.Timestamp("2026-01-31")].iloc[0]
        # "1.234,56" + "2.000,00" em R$ cheios -> R$ milhões
        assert jan.valor_mi == pytest.approx((1234.56 + 2000.0) / 1e6)
        assert jan.titulos == 2
        fev = df[df.data == pd.Timestamp("2026-02-28")].iloc[0]
        assert fev.valor_mi == pytest.approx(1500.0 / 1e6)
        assert fev.titulos == 1

    def test_processar_estoque_csv_ausente_devolve_vazio(self, base_tmp,
                                                         tmp_path,
                                                         monkeypatch):
        bruto = tmp_path / "dados" / "bruto"
        bruto.mkdir(parents=True)
        monkeypatch.setattr(tesouro, "BRUTO", bruto)
        df = tesouro.processar_estoque_csv()
        assert isinstance(df, pd.DataFrame) and df.empty


# ------------------------------------------------------- Tesouro: CKAN fake

CKAN = tesouro.CKAN
RECURSOS = [
    {"format": "XLSX", "name": "Anexo 2.9", "url": "https://arq/fatores.xlsx"},
    {"format": "CSV", "name": "Série histórica",
     "url": "https://arq/fatores.csv"},
    {"format": "XLSX", "name": "Metadados do anexo",
     "url": "https://arq/meta.xlsx"},
    {"format": "PDF", "name": "Descrição", "url": "https://arq/doc.pdf"},
]


@responses.activate
def test_descobrir_url_filtra_formato_e_metadados():
    responses.add(responses.GET, CKAN,
                  json={"result": {"resources": RECURSOS}}, status=200)
    rec = tesouro._descobrir_url("fatores-de-variacao-da-divida-publica-federal")
    assert rec == {"xlsx": "https://arq/fatores.xlsx",
                   "csv": "https://arq/fatores.csv"}


@responses.activate
def test_baixar_grava_arquivos_e_metadados(base_tmp, sem_sleep):
    """Fluxo completo: CKAN descobre os recursos e baixar_com_cache grava
    cada anexo com procedência (meta.json) — tudo fake."""
    responses.add(responses.GET, CKAN,
                  json={"result": {"resources": RECURSOS}}, status=200)
    responses.add(responses.GET, re.compile(r"https://arq/.*"),
                  body=b"conteudo", status=200,
                  headers={"ETag": '"v1"'})
    baixados = tesouro.baixar()
    assert set(baixados) == {"estoque.xlsx", "estoque.csv",
                             "fatores.xlsx", "fatores.csv",
                             "emissoes.xlsx", "emissoes.csv"}
    for p in baixados.values():
        assert p.exists() and p.with_name(p.name + ".meta.json").exists()
