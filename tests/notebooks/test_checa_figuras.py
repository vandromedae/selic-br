"""Fase 6 — checa_figuras.py promovido a teste pytest.

Executa as células de código de cada notebook (com `salvar` trocado por um
guardião que NÃO grava em viz/figs) e exige zero colisões de texto:

- rótulo x rótulo (área > 25 px²);
- rótulo x título/legenda;
- texto fora da área da figura salva (tight bbox + pad).

Cada notebook roda ~1–3 s; os 10 juntos ficam ~18 s, dentro do orçamento
de 1 min da suíte padrão.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import pytest

from scripts.checa_figuras import checar

RAIZ = Path(__file__).resolve().parents[2]
NOTEBOOKS = sorted((RAIZ / "notebooks").glob("*.ipynb"))


@pytest.fixture(autouse=True)
def _restaura_rcparams():
    """Os notebooks chamam estilo() e mudam rcParams globais do processo."""
    antes = mpl.rcParams.copy()
    yield
    mpl.rcParams.update(antes)


@pytest.mark.parametrize("nb", NOTEBOOKS, ids=lambda p: p.stem)
def test_figuras_sem_colisoes(nb, monkeypatch):
    """`problems == 0` para todas as figuras do notebook."""
    monkeypatch.chdir(RAIZ)  # as células localizam src/ a partir do cwd
    problemas, figuras = checar(nb)
    assert figuras, f"{nb.name} não gerou nenhuma figura"
    assert problemas == [], f"{nb.name}: " + "; ".join(problemas)
