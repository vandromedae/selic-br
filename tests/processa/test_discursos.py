"""Fase 3 — testes de `src/processa/discursos.py` com corpus sintético.

Discursos montados à mão no tmp (índice + textos) provam: recorte do
catálogo (ano/url/texto), frase real → trecho com autor/título/pos,
matriz discursos × temas, ruído (`dens > 0,40`) e classificação de
formato (slide vs prosa).

O fixture `discursos_tmp` redireciona `INDICE`/`TEXTO_DIR` do módulo e
limpa os caches `lru_cache` — sem isso, texto de um teste vazaria para
o próximo.
"""
from __future__ import annotations

import pandas as pd
import pytest

from src.extratores import base
from src.processa import discursos as disc

# discurso sintético (4 frases, todas ≥ 4 palavras)
D_101 = (
    "A taxa de juros reais permanece elevada. "
    "O mercado financeiro projeta curva de juros para 2027. "
    "A inflação segue acima do esperado pelos analistas. "
    "As expectativas continuam desancoradas segundo o Focus."
)
TITULO_101 = "Apresentação do Presidente Roberto Campos Neto no evento"


@pytest.fixture
def discursos_tmp(tmp_path, base_tmp, monkeypatch):
    # base_tmp É OBRIGATÓRIO aqui: salvar_trechos()/ruidos() gravam em
    # base.PROCESSADO — sem o redirecionamento, o parquet REAL do repo
    # seria sobrescrito.
    texto = tmp_path / "dados" / "bruto" / "discursos" / "texto"
    texto.mkdir(parents=True)
    proc = tmp_path / "dados" / "processado"
    proc.mkdir(parents=True)

    (texto / "d_101.txt").write_text(D_101, encoding="utf-8")
    (texto / "d_204.txt").write_text(
        "A reunião avaliou o cenário econômico nacional. "
        "O colegiado decidiu manter a decisão anunciada sobre a "
        "taxa de câmbio.", encoding="utf-8")

    pd.DataFrame({
        # entra no recorte (2021+, com url, com texto)
        "id": [101, 102, 103, 104, 204],
        "ano": [2023, 2020, 2021, 2022, 2024],
        "data": ["2023-06-07", "2020-03-18", "2021-05-05",
                 "2022-08-03", "2024-12-11"],
        "titulo": [TITULO_101,
                   "Discurso antigo fora da janela",
                   "Discurso sem url",
                   "Discurso sem texto extraído",
                   "Discurso neutro sobre o cenário"],
        "url_pdf": ["/conteudo/101.pdf", "/conteudo/102.pdf", None,
                    "/conteudo/104.pdf", "/conteudo/204.pdf"],
        "tamanho": [1000] * 5,
    }).to_csv(proc / "discursos_indice.csv", index=False)

    monkeypatch.setattr(disc, "INDICE", proc / "discursos_indice.csv")
    monkeypatch.setattr(disc, "TEXTO_DIR", texto)
    monkeypatch.setattr(disc, "PROC_DIR", proc)
    disc._texto.cache_clear()
    disc._frases.cache_clear()
    yield tmp_path
    disc._texto.cache_clear()
    disc._frases.cache_clear()


class TestCarregamento:
    def test_recorte_so_pega_o_que_tem_texto(self, discursos_tmp):
        cat = disc.carrega_catalogo()
        # 102: ano < 2021 · 103: url ausente · 104: sem arquivo de texto
        assert list(cat.id) == [101, 204]

    def test_autor_extraido_do_titulo(self, discursos_tmp):
        cat = disc.carrega_catalogo()
        assert cat.set_index("id").loc[101, "autor"] == "Roberto Campos Neto"

    def test_texto_ausente_falha_ruidosa(self, discursos_tmp):
        with pytest.raises(FileNotFoundError, match="rode src.extratores"):
            disc._texto(999)

    def test_nome_de_sem_padrao_vira_interrogacao(self):
        assert disc.nome_de("Discurso sem nome no título") == "?"


class TestTrechos:
    def test_frase_real_vira_trecho_com_autor(self, discursos_tmp):
        df = disc.trechos("juro real")
        assert len(df) == 1
        r = df.iloc[0]
        assert r.id == 101 and r.ano == 2023 and r.data == "2023-06-07"
        assert r.autor == "Roberto Campos Neto"
        assert r.titulo == TITULO_101
        assert r.pos == 0 and r.tema == "juro real"
        # contexto ±1: frases 0 e 1
        assert "juros reais permanece" in r.trecho
        assert "curva de juros para 2027" in r.trecho

    def test_tema_com_duas_frases_dois_trechos(self, discursos_tmp):
        df = disc.trechos("mercado financeiro")
        assert len(df) == 2
        assert sorted(df.pos) == [1, 3]  # frase da curva + frase do Focus

    def test_tema_fora_de_temas_levanta(self, discursos_tmp):
        with pytest.raises(KeyError, match="não está em TEMAS"):
            disc.trechos("swap")

    def test_esquema_das_colunas(self, discursos_tmp):
        assert list(disc.trechos("câmbio").columns) == disc.COLS_TRECHOS


class TestTemasEAutor:
    def test_matriz_discursos_por_tema(self, discursos_tmp):
        mat = disc.temas()
        assert list(mat.id) == [101, 204]
        linha = mat.set_index("id").loc[101]
        assert linha["juro real"] == 1
        assert linha["mercado financeiro"] == 2
        assert linha["surpresa inflacionária"] == 1
        assert linha["credibilidade"] == 1

    def test_por_autor_soma_os_temas(self, discursos_tmp):
        a = disc.por_autor()
        assert list(a.autor) == ["Roberto Campos Neto", "?"]
        guillen = a.set_index("autor").loc["Roberto Campos Neto"]
        assert guillen["total"] == 5  # 1 + 2 + 1 + 1
        assert a.iloc[0].total >= a.iloc[1].total  # ordenado por total


# ------------------------------------------------------------------ ruído


class TestDensidade:
    def test_string_vazia_e_espacos_sao_ruido_maximo(self):
        assert disc.densidade("") == 1.0
        assert disc.densidade("   ") == 1.0

    def test_prosa_fica_abaixo_do_limiar(self):
        prosa = "A inflação segue acima da meta esperada pelo Comitê."
        assert disc.densidade(prosa) < 0.40

    def test_tabela_de_slide_passa_do_limiar(self):
        slide = "2025: 4,5% 2026: 3,0% 1.234,56 R$ 880 bi"
        assert disc.densidade(slide) > 0.40

    def test_numeros_no_meio_da_prosa_sobem(self):
        assert disc.densidade("IPCA 4,5%") > disc.densidade(
            "A inflação segue acima da meta esperada pelo Comitê.")


class TestRuidos:
    def _salvar_trechos(self, base_tmp):
        df = pd.DataFrame({
            "id": [101, 204],
            "data": ["2023-06-07", "2024-12-11"],
            "ano": [2023, 2024],
            "autor": ["Roberto Campos Neto", "?"],
            "titulo": [TITULO_101, "Discurso neutro sobre o cenário"],
            "pos": [0, 0],
            "tema": ["juro real", "câmbio"],
            "trecho": ["A taxa de juros reais permanece elevada.",
                       "2025: 4,5% 2026: 3,0% 1.234,56 R$ 880 bi"],
        })
        base.salvar_parquet(df, "discursos_trechos")

    def test_so_os_trechos_de_tabela_entram(self, discursos_tmp, base_tmp):
        self._salvar_trechos(base_tmp)
        r = disc.ruidos()
        assert list(r.id) == [204]  # o de prosa (dens ~0,02) fica de fora
        assert (r.densidade > 0.40).all()
        assert list(r.columns) == ["id", "data", "autor", "tema", "pos",
                                   "densidade", "trecho", "url"]
        assert r.url.iloc[0] == "/conteudo/204.pdf"  # merge com o catálogo

    def test_limiar_parametrizavel(self, discursos_tmp, base_tmp):
        self._salvar_trechos(base_tmp)
        r = disc.ruidos(limiar=0.0)
        assert sorted(r.id) == [101, 204]


# ----------------------------------------------------------------- formato


class TestFormatos:
    def _salvar(self, discursos_tmp, textos: dict[int, str],
                titulos: dict[int, str]):
        proc = discursos_tmp / "dados" / "processado"
        linhas = []
        for id_, txt in textos.items():
            (discursos_tmp / "dados" / "bruto" / "discursos" / "texto"
             / f"d_{id_}.txt").write_text(txt, encoding="utf-8")
            linhas.append({"id": id_, "ano": 2024, "data": "2024-06-05",
                           "titulo": titulos[id_], "url_pdf": f"/x/{id_}.pdf",
                           "tamanho": 100})
        pd.DataFrame(linhas).to_csv(
            proc / "discursos_indice.csv", index=False)
        disc._texto.cache_clear()
        disc._frases.cache_clear()

    def test_titulo_apresentacao_e_slide(self, discursos_tmp):
        self._salvar(
            discursos_tmp,
            textos={101: "A inflação segue acima da meta esperada."},
            titulos={101: "Apresentação do Diretor sobre o cenário"})
        f = disc.formatos().set_index("id")
        assert f.loc[101, "formato"] == "slide"
        assert f.loc[101, "motivo"] == "titulo_apresentacao"

    def test_tres_fontes_marca_slide(self, discursos_tmp):
        texto = ("A inflação segue acima da meta esperada. "
                 "Fonte: BCB. Fonte: IBGE. Fonte: Tesouro.")
        self._salvar(discursos_tmp, textos={101: texto},
                     titulos={101: "Discurso neutro"})
        f = disc.formatos().set_index("id")
        assert f.loc[101, "formato"] == "slide"
        assert f.loc[101, "motivo"] == "fontes_3"

    def test_dez_bullets_marca_slide(self, discursos_tmp):
        texto = "A inflação segue acima da meta. " + "• item " * 10
        self._salvar(discursos_tmp, textos={101: texto},
                     titulos={101: "Discurso neutro"})
        f = disc.formatos().set_index("id")
        assert f.loc[101, "formato"] == "slide"
        assert f.loc[101, "motivo"].startswith("bullets_")

    def test_prosa_sem_marcadores(self, discursos_tmp):
        texto = ("A inflação segue acima da meta esperada pelo Comitê. "
                 "O colegiado decidiu manter a decisão anunciada.")
        self._salvar(discursos_tmp, textos={101: texto},
                     titulos={101: "Discurso neutro"})
        f = disc.formatos().set_index("id")
        assert f.loc[101, "formato"] == "prosa"
        assert f.loc[101, "motivo"] == "-"


# ------------------------------------------------------------- salvar_trechos


class TestSalvarTrechos:
    def test_grava_parquet_no_tmp(self, discursos_tmp, base_tmp):
        p = disc.salvar_trechos()
        assert p == base.PROCESSADO / "discursos_trechos.parquet"
        assert str(p).startswith(str(discursos_tmp))  # nunca o repo
        df = pd.read_parquet(p)
        assert list(df.columns) == disc.COLS_TRECHOS
        assert len(df) >= 4
        assert sorted(df.id.unique()) == [101, 204]

    def test_corpus_sem_ocorrencias_grava_vazio(self, discursos_tmp, base_tmp,
                                                capsys, monkeypatch):
        monkeypatch.setattr(disc, "TEMAS", {"termo inexistente": "zzzqqq"})
        p = disc.salvar_trechos()
        assert "0 trechos" in capsys.readouterr().out
        df = pd.read_parquet(p)
        assert df.empty and list(df.columns) == disc.COLS_TRECHOS
