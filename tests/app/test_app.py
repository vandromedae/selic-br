"""Fase 6 — AppTest do Streamlit: o app carrega e as 8 páginas renderizam.

Usa `streamlit.testing.v1.AppTest` sobre os dados atuais de
`dados/processado/` (sem rede). Uma única sessão percorre as 8 opções do
radio lateral: nenhuma página pode levantar exceção e cada uma precisa
renderizar conteúdo (~4 s no total).
"""
from __future__ import annotations

from pathlib import Path

from streamlit.testing.v1 import AppTest

RAIZ = Path(__file__).resolve().parents[2]
APP = str(RAIZ / "app" / "app.py")

PAGINAS = [
    "Visão geral",
    "P1 · Os juros se justificam?",
    "P2 · Quem recebe os juros?",
    "P3 · Os juros amortizam a dívida?",
    "P4 · Os juros geram capital produtivo?",
    "P5 · Houve propositalidade?",
    "Transparência: lacunas",
    "Fontes e metodologia",
]


def _figuras(at):
    return (len(at.get("plotly_chart")) + len(at.get("pyplot"))
            + len(at.get("vega_lite_chart")))


def test_carrega_sem_excecao():
    at = AppTest.from_file(APP, default_timeout=120).run()
    assert not at.exception, f"app explodiu na carga: {at.exception[0].value}"
    assert at.sidebar.radio, "sem o radio lateral de páginas"


def test_as_oito_paginas_estao_no_radio():
    at = AppTest.from_file(APP, default_timeout=120).run()
    assert list(at.sidebar.radio[0].options) == PAGINAS


def test_cada_pagina_renderiza_sem_excecao():
    at = AppTest.from_file(APP, default_timeout=120).run()
    assert list(at.sidebar.radio[0].options) == PAGINAS
    for pagina in PAGINAS:
        at.sidebar.radio[0].set_value(pagina)
        at.run()
        assert not at.exception, \
            f"{pagina}: {[str(e.value) for e in at.exception]}"
        conteudo = len(at.markdown) + len(at.dataframe) + _figuras(at)
        assert conteudo > 0, f"{pagina}: renderizou sem conteúdo"
