"""Fase 3 — testes de `src/processa/atas_copom.py` com corpus sintético.

Uma ata montada à mão no tmp (`ata_999.txt` + catálogo `copom_atas.csv`)
provada: frase real → trecho citável com nº da ata, data e contexto ±1;
`KeyError` para tema fora de `TEMAS`; e o fallback de `salvar_trechos`
quando o corpus não tem NENHUMA ocorrência (zero ocorrências é resultado
legítimo, não erro).

O fixture `atas_tmp` redireciona `RAIZ`/`TEXTO_DIR` do módulo e limpa os
caches `lru_cache` de `_texto`/`_frases` — sem isso, o texto de um teste
vazaria para o próximo.
"""
from __future__ import annotations

import pandas as pd
import pytest

from src.extratores import base
from src.processa import atas_copom as ac

# ata sintética: 4 frases (todas ≥ 4 palavras, entram no índice)
ATA_999 = (
    "A reunião do Copom decidiu manter a taxa básica de juros. "
    "O balanço de riscos aponta risco fiscal elevado para a economia. "
    "A inflação segue acima da meta projetada. "
    "As expectativas permanecem ancoradas."
)


@pytest.fixture
def atas_tmp(tmp_path, base_tmp, monkeypatch):
    # base_tmp É OBRIGATÓRIO aqui: salvar_trechos() grava em
    # base.PROCESSADO — sem o redirecionamento, o parquet REAL do repo
    # seria sobrescrito (aconteceu uma vez, 11/2026; parquet restaurado
    # com git restore).
    texto = tmp_path / "dados" / "bruto" / "copom" / "texto"
    texto.mkdir(parents=True)
    proc = tmp_path / "dados" / "processado"
    proc.mkdir(parents=True)
    (texto / "ata_999.txt").write_text(ATA_999, encoding="utf-8")
    pd.DataFrame({
        "num": [999],
        "data": ["2026-01-15"],
        "ano": [2026],
        "arquivo": ["copom/ata_999.pdf"],
        "texto": ["copom/texto/ata_999.txt"],
        "n_caracteres": [len(ATA_999)],
    }).to_csv(proc / "copom_atas.csv", index=False)

    monkeypatch.setattr(ac, "RAIZ", tmp_path)
    monkeypatch.setattr(ac, "TEXTO_DIR", texto)
    ac._texto.cache_clear()
    ac._frases.cache_clear()
    yield tmp_path
    ac._texto.cache_clear()
    ac._frases.cache_clear()


class TestCarregamento:
    def test_catalogo_e_frases(self, atas_tmp):
        cat = ac.carrega_catalogo()
        assert list(cat.num) == [999]
        atas = ac.carrega_atas()
        assert atas.n_frases.iloc[0] == 4  # as 4 frases têm ≥ 4 palavras

    def test_ata_ausente_falha_ruidosa(self, atas_tmp):
        with pytest.raises(FileNotFoundError, match="rode src.extratores"):
            ac._texto(1234)


class TestTrechos:
    def test_frase_real_vira_trecho_com_contexto(self, atas_tmp):
        df = ac.trechos("risco fiscal")
        assert len(df) == 1
        r = df.iloc[0]
        assert r.num == 999 and r.data == "2026-01-15" and r.ano == 2026
        assert r.tema == "risco fiscal"
        assert r.pos_ata == 1  # 2ª frase
        # janela ±1: frases 0, 1 e 2
        assert "decidiu manter a taxa básica" in r.trecho
        assert "risco fiscal elevado" in r.trecho
        assert "inflação segue acima da meta" in r.trecho

    def test_contexto_zero_so_a_frase(self, atas_tmp):
        df = ac.trechos("risco fiscal", contexto=0)
        assert df.trecho.iloc[0] == (
            "O balanço de riscos aponta risco fiscal elevado para a economia.")

    def test_tema_fora_de_temas_levanta(self, atas_tmp):
        with pytest.raises(KeyError, match="não está em TEMAS"):
            ac.trechos("swap")

    def test_esquema_das_colunas(self, atas_tmp):
        df = ac.trechos("risco fiscal")
        assert list(df.columns) == ac.COLS_TRECHOS


class TestTemas:
    def test_matriz_ata_por_tema(self, atas_tmp):
        mat = ac.temas()
        assert list(mat.num) == [999]
        assert mat["risco fiscal"].iloc[0] == 1
        assert mat["credibilidade"].iloc[0] == 1
        # "acima da meta projetada" não é nenhuma das regex de tema
        assert "meta de inflação" not in mat.columns

    def test_contagem_por_frase_nao_por_ocorrencia(self, atas_tmp):
        """Uma frase com várias expressões do mesmo tema conta 1 — evita
        que enumeração longa estufe um único trecho."""
        texto = ("A curva de juros sobe. O mercado financeiro reage ao "
                 "prêmio de risco da curva de juros. Derivativos e "
                 "mercado financeiro reagem.")
        (atas_tmp / "dados" / "bruto" / "copom" / "texto" / "ata_999.txt"
         ).write_text(texto, encoding="utf-8")
        ac._frases.cache_clear()
        mat = ac.temas()
        # 3 frases com a expressão (a 2ª tem 3 alternativas casando) → 3
        assert mat["mercado financeiro"].iloc[0] == 3
        assert "juro real" not in mat.columns


class TestSalvarTrechos:
    def test_grava_parquet_no_tmp(self, atas_tmp):
        p = ac.salvar_trechos()
        assert p == base.PROCESSADO / "copom_trechos.parquet"
        assert str(p).startswith(str(atas_tmp))  # nunca o parquet do repo
        df = pd.read_parquet(p)
        assert list(df.columns) == ac.COLS_TRECHOS
        assert len(df) >= 2
        assert (df.num == 999).all()
        # ordenado por num, tema, pos_ata
        assert df[["num", "tema", "pos_ata"]].values.tolist() == sorted(
            df[["num", "tema", "pos_ata"]].values.tolist())

    def test_corpus_sem_ocorrencias_grava_vazio(self, atas_tmp, capsys,
                                                monkeypatch):
        """Zero ocorrências é resultado legítimo (corpus sem as
        expressões): salva vazio com o esquema, sem estourar o concat."""
        monkeypatch.setattr(ac, "TEMAS", {"termo inexistente": "zzzqqq"})
        p = ac.salvar_trechos()
        assert str(p).startswith(str(atas_tmp))  # nunca o parquet do repo
        assert "0 trechos" in capsys.readouterr().out
        df = pd.read_parquet(p)
        assert df.empty and list(df.columns) == ac.COLS_TRECHOS
