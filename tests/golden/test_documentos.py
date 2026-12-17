"""Golden tests — corpus de documentos de posição (Fase 4).

Leem `dados/` do repositório em modo SOMENTE-LEITURA (sem fixture
`base_tmp`: o caminho real é o alvo destes testes) e nunca gravam — em
particular, `documentos.salvar()` não é chamado.

Trava o que está publicado no README:
- 52/52 citações verbatim em 7 documentos;
- a tabela `dados/processado/documentos_verificacao.csv` (70 linhas ×
  7 colunas) idêntica à recomputação das 6 funções de verificação;
- as contagens de status dessa tabela.
"""
from __future__ import annotations

import re

import pandas as pd
import pytest

from src.processa import documentos as doc

pytestmark = pytest.mark.golden


# ---------------------------------------------------------------- verbatim
class TestVerbatim:
    def test_52_de_52_citacoes_verbatim_em_7_documentos(self):
        tr = doc.trechos()
        assert len(tr) == 52
        assert int(tr.verbatim_ok.sum()) == 52
        assert tr.id_doc.nunique() == 7
        assert set(tr.id_doc) <= {d["id"] for d in doc.DOCS}

    def test_parquet_publicado_tambem_52_de_52(self):
        tr = pd.read_parquet("dados/processado/documentos_trechos.parquet")
        assert len(tr) == 52
        assert int(tr.verbatim_ok.sum()) == 52

    def test_toda_citacao_tem_tema_e_nota(self):
        tr = doc.trechos()
        assert tr.tema.notna().all() and tr.nota.notna().all()


# ------------------------------------------------------- verificação (CSV)
def _recomputa_verificacao() -> pd.DataFrame:
    """Roda as 6 funções de verificação (somente leitura de séries)."""
    return pd.concat([
        doc.verificacao_eu_acuso().assign(documento="eu_acuso_2026"),
        doc.verificacao_kanczuk().assign(documento="kanczuk_asa_2025"),
        doc.verificacao_febraban().assign(documento="febraban_sidney_2026"),
        doc._com_documento_anbima(),
        doc.verificacao_bresser().assign(
            documento="bresser_lara_resende_2026"),
        doc.verificacao_lara_nota().assign(documento="lara_nota_2026_11"),
    ], ignore_index=True)


class TestVerificacaoPublicada:
    def test_recomputacao_identica_ao_csv_cell_a_cell(self):
        ver = _recomputa_verificacao().astype(str).fillna("")
        csv = pd.read_csv("dados/processado/documentos_verificacao.csv",
                          dtype=str).fillna("")
        assert list(ver.columns) == list(csv.columns)
        assert ver.shape == (70, 7)
        iguais = ver.values == csv.values
        assert iguais.all(), (
            f"{(~iguais).sum()} células divergentes — o CSV publicado "
            "não bate com a recomputação; regenerar ou investigar")

    def test_contagens_de_status_travadas(self):
        csv = pd.read_csv("dados/processado/documentos_verificacao.csv")
        s = csv.status
        assert len(csv) == 70
        assert csv.documento.nunique() == 7
        # distribuição publicada (lê-se "o que está confere segue conferindo").
        # Atualização 16/12/2026: 37 -> 38 "confere" (e 7 -> 6 "não
        # confere") porque o SGS revisou o PIB de 2025 e a Dívida/PIB de
        # ~5,7 p.p. passou a cair na tolerância (5,1 -> 5,4 p.p.). Os
        # números do artigo sobre as alegações não mudam de sentido.
        assert int(s.str.startswith("confere").sum()) == 38
        assert int(s.str.startswith("não confere").sum()) == 6
        assert int(s.str.startswith("não verificável").sum()) == 15
        assert int(s.str.startswith("não testado").sum()) == 1
        assert int(s.str.startswith("não é dado").sum()) == 1
        # as 9 linhas restantes são notas/ressalvas específicas
        resto = ~(s.str.startswith("confere") | s.str.startswith("não"))
        assert int(resto.sum()) == 9

    def test_linhas_por_documento(self):
        csv = pd.read_csv("dados/processado/documentos_verificacao.csv")
        assert csv.groupby("documento").size().to_dict() == {
            "anbima_2025_01": 5,
            "anbima_2025_09": 4,
            "bresser_lara_resende_2026": 15,
            "eu_acuso_2026": 17,
            "febraban_sidney_2026": 5,
            "kanczuk_asa_2025": 7,
            "lara_nota_2026_11": 17,
        }

    def test_todos_os_7_documentos_tem_linhas_na_verificacao(self):
        # 6 funções de verificação; a anbima gera 2 documentos (jan/sep)
        ver = _recomputa_verificacao()
        assert set(ver.documento) == {
            "eu_acuso_2026", "kanczuk_asa_2025", "febraban_sidney_2026",
            "anbima_2025_01", "anbima_2025_09",
            "bresser_lara_resende_2026", "lara_nota_2026_11",
        }


# ------------------------------------------- status derivado do dado
# Regressão de 16/12/2026: duas linhas traziam no campo `status` um
# número/mês digitado à mão no código ("40,2% em set/26", "consenso Focus
# para 2027 está em 12,78%") enquanto `nosso_valor` já era recalculado a
# cada atualização de dado — a própria tabela se contradizia. O status é
# derivado do dado que a linha mede; literal digitado só sobrevive se for
# verdade para sempre.

_MESES = {"jan": 1, "fev": 2, "mar": 3, "abr": 4, "mai": 5, "jun": 6,
          "jul": 7, "ago": 8, "set": 9, "out": 10, "nov": 11, "dez": 12}
# no STATUS, o padrão do bug é um VALOR datado: "40,2% em set/26". Menções
# narrativas a datas ("de mai/2022 em diante, não de jan/2022") comparam com
# o artigo e ficam de fora de propósito — o teste não quer travar prosa.
_RE_VALOR_DATADO = re.compile(
    r"\d{1,3}[.,]\d{1,2}%?\s+em\s+"
    r"(jan|fev|mar|abr|mai|jun|jul|ago|set|out|nov|dez)/(\d{2})(?!\d)",
    re.I)
# no dado medido aceita também a forma numérica ("10/2026", "10/26")
_RE_MES_NUM = re.compile(r"\b(0[1-9]|1[0-2])/(\d{2}|\d{4})\b")
_RE_MES_NOME = re.compile(
    r"\b(jan|fev|mar|abr|mai|jun|jul|ago|set|out|nov|dez)/(\d{2}|\d{4})\b",
    re.I)


def _meses_do_status(texto: str) -> set[tuple[int, int]]:
    """`(ano, mês)` dos valores datados (`40,2% em set/26`) do status."""
    return {
        (2000 + int(m.group(2)), _MESES[m.group(1).lower()])
        for m in _RE_VALOR_DATADO.finditer(str(texto))
    }


def _datas_medidos(texto: str) -> set[tuple[int, int]]:
    """`(ano, mês)` de tudo o que a linha mede: `out/26`, `10/26`, `10/2026`."""
    out = {
        (int(m.group(2)) if int(m.group(2)) > 100 else 2000 + int(m.group(2)),
         _MESES[m.group(1).lower()])
        for m in _RE_MES_NOME.finditer(str(texto))
    }
    for m in _RE_MES_NUM.finditer(str(texto)):
        ano = int(m.group(2))
        out.add((ano if ano > 100 else 2000 + ano, int(m.group(1))))
    return out


class TestStatusDerivadoDoDado:
    def test_status_só_data_valores_com_meses_que_a_linha_mediu(self):
        ver = _recomputa_verificacao()
        for _, r in ver.iterrows():
            do_status = _meses_do_status(r.status)
            if not do_status:
                continue
            medidos = (_datas_medidos(r.nosso_valor)
                       | _datas_medidos(r.alegacao)
                       | _datas_medidos(r.artigo))
            for data in do_status - medidos:
                pytest.fail(
                    f"[{r.documento}] {r.alegacao[:60]!r}: o status cita "
                    f"{data[1]:02d}/{data[0] % 100:02d}, mês que esta linha "
                    "não mede — literal digitado à mão; derivar do dado "
                    f"(nosso_valor = {r.nosso_valor})")

    def test_status_do_focus_igual_ao_nosso_valor(self):
        ver = _recomputa_verificacao()
        linhas = ver[ver.status.str.contains("consenso Focus", na=False)]
        assert len(linhas) == 1, (
            "a linha do Focus mudou de forma — ajustar este teste junto")
        r = linhas.iloc[0]
        m_status = re.search(r"consenso Focus para 2027 está em ([\d.,]+)",
                             r.status)
        m_nosso = re.search(r"Focus 2027 ([\d.,]+)", r.nosso_valor)
        assert m_status and m_nosso, (
            f"formato mudou — status={r.status!r} nosso={r.nosso_valor!r}; "
            "ajustar este teste e o código juntos")
        v_status = float(m_status.group(1).replace(",", "."))
        v_nosso = float(m_nosso.group(1).replace(",", "."))
        assert v_status == pytest.approx(v_nosso), (
            f"status diz {m_status.group(1)} mas o Focus medido é "
            f"{m_nosso.group(1)} — literal digitado à mão")


# --------------------------------------- textos derivados do dado (DOCS/TRECHOS)
# Regressão de 16/12/2026: a mesma classe de bug do status, agora nos textos
# exportados — `DOCS.bresser.tese` e `TRECHOS.nota` traziam número digitado
# à mão ("40,2% em set/26", "4,25%", "6,91%", estoque "10,0%" sem mês)
# enquanto a verificação publicada já recalculava (41,8% em out/26, 4,22%,
# 6,87%). Texto publicado tem de citar o que o dado mede, com o mês que o
# dado mediu. (`trecho` é citação verbatim do artigo — não se toca.)


def _ntnf_medido() -> str:
    """`41,8% em out/26` — não-residentes no NTN-F (RMD 2.8), último mês."""
    det = pd.read_parquet("dados/processado/rmd_detentores_titulo.parquet")
    det["data"] = pd.to_datetime(det.data)
    s = det[(det.detentor == "Não-residente")
            & (det.titulo == "NTN-F")].sort_values("data")
    assert not s.empty, "RMD 2.8 sem NTN-F de não-residentes"
    ult = s.iloc[-1]
    pct = f"{float(ult.participacao) * 100:.1f}".replace(".", ",")
    return f"{pct}% em {doc._mes_curto(ult.data)}"


def _estoque_total_medido() -> str:
    """`10,0% (out/26)` — não-residentes sobre o estoque total (RMD 2.7)."""
    det = pd.read_parquet("dados/processado/rmd_detentores.parquet")
    det = det[det.detentor == "Não-residentes"].copy()
    det["data"] = pd.to_datetime(det.data)
    assert not det.empty, "RMD 2.7 sem 'Não-residentes'"
    ult = det.sort_values("data").iloc[-1]
    pct = f"{float(ult.participacao) * 100:.1f}".replace(".", ",")
    return f"{pct}% ({doc._mes_curto(ult.data)})"


class TestTextosDerivadosDoDado:
    def test_tese_e_nota_citam_ntnf_e_estoque_medidos(self):
        ntnf, estoque = _ntnf_medido(), _estoque_total_medido()
        idx = doc.indice()
        tese = idx.loc[idx.id == "bresser_lara_resende_2026", "tese"].iloc[0]
        assert ntnf in tese, (
            f"a tese publicada não cita o NTN-F medido ({ntnf}) — literal "
            "digitado à mão; derivar do parquet (RMD 2.8)")
        tr = doc.trechos()
        nota = tr[(tr.id_doc == "bresser_lara_resende_2026")
                  & tr.nota.str.contains("negociados na Bolsa",
                                         na=False)].nota
        assert len(nota) == 1, "o TRECHOS da alegação de 40% mudou de forma"
        assert ntnf in nota.iloc[0], (
            f"a nota não cita o NTN-F medido ({ntnf}) — literal digitado "
            "à mão")
        assert estoque in nota.iloc[0], (
            f"a nota não cita o estoque total medido ({estoque}) com o mês "
            "que o mediu — literal digitado à mão")

    def test_notas_de_ajuste_e_rentistas_iguais_a_verificacao(self):
        # fonte única: a própria verificação publicada (mesmo número da
        # tabela documentos_verificacao.csv)
        ver = doc.verificacao_bresser()
        ajuste = ver.loc[ver.alegacao == "Ajuste fiscal de ~4% do PIB",
                         "nosso_valor"].iloc[0]
        rent = ver.loc[ver.alegacao == "Rentistas capturam 5% do PIB",
                       "nosso_valor"].iloc[0]
        m = re.search(r"([\d.]+) \(2025\)", str(rent))
        assert m, f"formato do nosso_valor dos rentistas mudou: {rent!r}"
        ajuste_txt = f"{float(ajuste):.2f}".replace(".", ",")
        rent_txt = f"{float(m.group(1)):.2f}".replace(".", ",")
        tr = doc.trechos()
        n_aj = tr[tr.nota.str.contains("ajuste — conferida", na=False)].nota
        n_rent = tr[tr.nota.str.contains("fluxo total medido", na=False)].nota
        assert len(n_aj) == 1 and len(n_rent) == 1, (
            "as notas de ajuste/rentistas mudaram de forma — ajustar "
            "este teste e o código juntos")
        assert ajuste_txt in n_aj.iloc[0], (
            f"a nota do ajuste diz outro número que a verificação "
            f"(esperado {ajuste_txt}%) — literal digitado à mão")
        assert rent_txt in n_rent.iloc[0], (
            f"a nota dos rentistas diz outro número que a verificação "
            f"(esperado {rent_txt}%) — literal digitado à mão")

    def test_arquivos_publicados_tambem_derivados(self):
        # o que está gravado em dados/processado/ tem de casar com a
        # recomputação — senão o parquet/CSV publicado envelhece sozinho
        ntnf, estoque = _ntnf_medido(), _estoque_total_medido()
        ver = doc.verificacao_bresser()
        ajuste = f"{float(ver.loc[ver.alegacao == 'Ajuste fiscal de ~4% do PIB', 'nosso_valor'].iloc[0]):.2f}".replace(".", ",")
        idx = pd.read_csv("dados/processado/documentos_indice.csv")
        tese = idx.loc[idx.id == "bresser_lara_resende_2026", "tese"].iloc[0]
        assert ntnf in tese, (
            "documentos_indice.csv publicado está com literal velho — "
            "rodar `python -m src.processa.documentos`")
        tr = pd.read_parquet("dados/processado/documentos_trechos.parquet")
        notas = tr[(tr.id_doc == "bresser_lara_resende_2026")
                   & tr.nota.str.contains("negociados na Bolsa",
                                          na=False)].nota
        assert len(notas) == 1 and ntnf in notas.iloc[0] \
            and estoque in notas.iloc[0], (
            "documentos_trechos.parquet publicado está com literal velho — "
            "rodar `python -m src.processa.documentos`")
        n_aj = tr[tr.nota.str.contains("ajuste — conferida", na=False)].nota
        assert len(n_aj) == 1 and ajuste in n_aj.iloc[0], (
            "documentos_trechos.parquet publicado está com literal velho — "
            "rodar `python -m src.processa.documentos`")
