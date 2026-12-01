"""Fase 6 — execução completa dos notebooks com `nbconvert --execute` (lento).

Roda o notebook inteiro em kernel real (fora do padrão: `pytest -m lento`;
~4–5 s por notebook, ~45 s no total). ATENÇÃO: as células chamam
`salvar()` de verdade, então o teste REESCREVE `viz/figs/*.png` — é o
próprio comportamento do notebook, não um efeito colateral do teste
(`git status` pode acusar os PNGs de figura).

Falha se qualquer célula levantar exceção (nbconvert propaga
CellExecutionError e retorna != 0).
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.lento

RAIZ = Path(__file__).resolve().parents[2]
NOTEBOOKS = sorted((RAIZ / "notebooks").glob("*.ipynb"))


@pytest.mark.parametrize("nb", NOTEBOOKS, ids=lambda p: p.stem)
def test_executa_sem_erro(nb):
    cmd = [sys.executable, "-m", "nbconvert", "--to", "notebook",
           "--execute", "--stdout", str(nb)]
    r = subprocess.run(cmd, cwd=RAIZ, capture_output=True, text=True,
                       timeout=600)
    assert r.returncode == 0, r.stderr[-3000:]
