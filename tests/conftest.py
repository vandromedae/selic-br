"""Fixtures compartilhadas da suíte de testes.

Nenhum teste toca os dados versionados do repositório: `base_tmp`
redireciona `RAIZ`/`BRUTO`/`PROCESSADO` do `base.py` para um diretório
temporário, então os parquets e o cache de `dados/` ficam intocados.

Rodar: pytest (na raiz do repo, com o ambiente conda juros_divida).
"""
from __future__ import annotations

import pytest

from src.extratores import base


@pytest.fixture
def base_tmp(tmp_path, monkeypatch):
    """RAIZ/BRUTO/PROCESSADO apontando para tmp — nenhum teste toca o repo."""
    monkeypatch.setattr(base, "RAIZ", tmp_path)
    monkeypatch.setattr(base, "BRUTO", tmp_path / "dados" / "bruto")
    monkeypatch.setattr(base, "PROCESSADO", tmp_path / "dados" / "processado")
    return tmp_path


@pytest.fixture
def sem_sleep(monkeypatch):
    """Acelera os loops de retry/revalidação (0,3s por download; 1,5–6s por
    tentativa de `get_json`), sem mudar o comportamento das funções."""
    monkeypatch.setattr(base.time, "sleep", lambda _s: None)
