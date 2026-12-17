"""Golden tests — corpora publicados (Fase 4).

Somente-leitura sobre `dados/processado/` e `dados/bruto/*/texto/`:

- atas do Copom: 48 atas, 1.153 trechos, contagens por tema;
- discursos: 1.557 índices, 46 textos, 926 trechos em 45 documentos,
  ruído/formato calibrados, autores;
- silêncios: "swap" e "swap cambial" = 0 nos dois corpora;
- cobertura temporal das séries analíticas.

Atualização de 16/12/2026 (Frente 1): 283ª ata e discurso 1772 entraram
no corpus — os contadores acima são daí.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from src.processa import discursos as disc
from src.processa import indicadores as ind

pytestmark = pytest.mark.golden

BRUTO = Path("dados/bruto")


@pytest.fixture(scope="module")
def ct():
    return pd.read_parquet("dados/processado/copom_trechos.parquet")


@pytest.fixture(scope="module")
def dt():
    return pd.read_parquet("dados/processado/discursos_trechos.parquet")


# ------------------------------------------------------------ atas
class TestCorpusAtas:
    def test_48_atas_de_2021_a_2026(self):
        # 48 = 47 + a 283ª (8–9/12/2026, ata de 15/12/2026), coletada em
        # 16/12/2026 na atualização da Frente 1
        atas = pd.read_csv("dados/processado/copom_atas.csv")
        assert len(atas) == 48
        assert sorted(atas.ano.unique()) == [2021, 2022, 2023, 2024, 2025,
                                             2026]

    def test_1153_trechos(self, ct):
        # 1.133 (282ª) + 20 trechos novos da 283ª
        assert len(ct) == 1153

    def test_risco_fiscal_sobe_de_21_para_28(self, ct):
        s = ct[ct.tema == "risco fiscal"].groupby("ano").size()
        assert s[2021] == 21
        assert s[2025] == 28

    def test_credibilidade_sobe_de_1_para_44(self, ct):
        s = ct[ct.tema == "credibilidade"].groupby("ano").size()
        assert s[2021] == 1
        assert s[2025] == 44

    def test_juro_real_ex_ante_uma_vez(self, ct):
        # "juro real ex ante", 1 vez nas 48 atas (README)
        assert int((ct.tema == "juro real ex ante").sum()) == 1

    def test_silencio_do_swap_nas_atas(self):
        # "swap" aparece 0 vezes (minúsculo) no texto bruto das 48 atas
        for p in (BRUTO / "copom" / "texto").glob("*.txt"):
            assert "swap" not in p.read_text(encoding="utf-8"), p.name


# -------------------------------------------------------- discursos
class TestCorpusDiscursos:
    def test_1557_discursos_no_indice(self):
        # 1.556 + o discurso 1772 (26/11/2026, Picchetti na ASBA-BCBS),
        # aparecido na coleta de 16/12/2026
        ind_disc = pd.read_csv("dados/processado/discursos_indice.csv")
        assert len(ind_disc) == 1557
        assert ind_disc.ano.min() == 2002
        assert ind_disc.ano.max() == 2026

    def test_46_textos_extraidos(self):
        textos = list((BRUTO / "discursos" / "texto").glob("*.txt"))
        assert len(textos) == 46

    def test_926_trechos_em_45_documentos(self, dt):
        assert len(dt) == 926
        assert dt.id.nunique() == 45

    def test_texto_sem_tema_e_o_1705(self, dt):
        ids_txt = {int(p.stem[2:]) for p in
                   (BRUTO / "discursos" / "texto").glob("*.txt")}
        assert ids_txt - set(dt.id.unique()) == {1705}

    @pytest.mark.parametrize("limiar, n_trechos, n_discursos", [
        (0.40, 44, 25),   # calibração publicada (README / docstring)
        (0.45, 19, 11),
        (0.50, 10, 8),
    ])
    def test_calibracao_de_ruido(self, limiar, n_trechos, n_discursos):
        r = disc.ruidos(limiar=limiar)
        assert len(r) == n_trechos
        assert r.id.nunique() == n_discursos

    def test_formato_45_slide_1_prosa(self):
        f = disc.formatos()
        cont = f.formato.value_counts().to_dict()
        assert cont == {"slide": 45, "prosa": 1}
        assert f[f.formato == "prosa"].id.tolist() == [1262]

    def test_autores_por_trecho(self, dt):
        assert dt.autor.value_counts().to_dict() == {
            "Diogo Guillen": 462,
            "Bruno Serra Fernandes": 134,
            "Paulo Picchetti": 132,
            "Fabio Kanczuk": 107,
            "Roberto Campos Neto": 38,
            "Fernanda Guardado": 28,
            "Nilton David": 24,
            "Paulo Souza": 1,
        }

    def test_autores_por_discurso(self, dt):
        assert dt.groupby("autor").id.nunique().to_dict() == {
            "Diogo Guillen": 16,
            "Bruno Serra Fernandes": 10,
            "Paulo Picchetti": 5,
            "Nilton David": 5,
            "Fabio Kanczuk": 4,
            "Fernanda Guardado": 2,
            "Roberto Campos Neto": 2,
            "Paulo Souza": 1,
        }

    def test_silencio_do_swap_nos_discursos(self):
        # minúsculo "swap" = 0; "swap cambial" (qualquer caixa) = 0 —
        # as 4 ocorrências de "Swap" maiúsculo são CDS, Swap DI x pré e
        # inflation swaps, não o derivativo da tese.
        for p in (BRUTO / "discursos" / "texto").glob("*.txt"):
            t = p.read_text(encoding="utf-8")
            assert "swap" not in t, p.name
            assert "swap cambial" not in t.lower(), p.name

    def test_silencio_do_swap_cambial_nos_documentos(self):
        for p in (BRUTO / "documentos").glob("*.txt"):
            assert "swap cambial" not in p.read_text(
                encoding="utf-8").lower(), p.name


# --------------------------------------- dois corpora, mesma régua
@pytest.fixture(scope="module")
def pct():
    ct_ = pd.read_parquet("dados/processado/copom_trechos.parquet")
    dt_ = pd.read_parquet("dados/processado/discursos_trechos.parquet")
    return ((dt_.tema.value_counts() / len(dt_) * 100),
            (ct_.tema.value_counts() / len(ct_) * 100))


class TestComparacaoCorpora:
    @pytest.mark.parametrize("tema, disc_pct, atas_pct", [
        # participações publicadas no README (L324–326) com o corpus da
        # atualização de 16/12/2026: a 283ª entrou sem trecho de risco
        # externo e diluiu 20% -> 19,3% nas atas (discursos intactos)
        ("risco externo", 31, 19),
        ("mercado financeiro", 24, 19),
        ("risco fiscal", 3, 11),      # discursos 3% vs atas 11% (README)
        ("credibilidade", 2, 10),
        ("juro real ex ante", 1, 0),
    ])
    def test_participacoes_publicadas(self, pct, tema, disc_pct, atas_pct):
        d, a = pct
        assert abs(d.get(tema, 0.0) - disc_pct) < 0.6
        assert abs(a.get(tema, 0.0) - atas_pct) < 0.6


# ------------------------------------------------ cobertura temporal
class TestCoberturaTemporal:
    def test_juros_anuais_desde_2002(self):
        j = ind.juros_anuais()
        assert j.ano.min() == 2002
        assert j.ano.max() >= 2025
        assert len(j) == 25  # 2002–2026

    def test_detentores_anuais_desde_2007(self):
        d = ind.detentores_anuais()
        assert d.ano.min() == 2007
        assert d.ano.max() >= 2025

    def test_desemprego_desde_2012_03(self):
        des = pd.read_parquet("dados/processado/desemprego.parquet")
        assert des.data.min() == pd.Timestamp("2012-03-31")

    def test_custo_medio_dpf_desde_2005_01(self):
        cm = ind.custo_medio_dpf()
        assert cm.data.min() == pd.Timestamp("2005-01-31")

    def test_macro_mensal_desde_2002(self):
        m = ind.macro_mensal()
        assert m.index.min() == pd.Timestamp("2002-01-31")
