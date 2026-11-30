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
        # distribuição publicada (lê-se "o que está confere segue conferindo")
        assert int(s.str.startswith("confere").sum()) == 37
        assert int(s.str.startswith("não confere").sum()) == 7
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
