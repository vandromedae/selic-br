"""Regression test — mês hardcoded numa fonte ≠ mês do dado processado.

Bug de 16/12/2026: `02_beneficiarios.ipynb` abria `cda_fi_202610.zip` (e os
CSVs `cda_fi_*_202610.csv` de dentro dele) enquanto `cvm_fundos_titulos.parquet`
já estava em 11/2026. A célula imprimia então

    CVM (11/2026): R$ 3,21 tri divulgados + R$ 769 bi confidenciais = ...

misturando **dois meses**: o divulgado (parquet, 11/2026) e o confidencial
(zip fixo, 10/2026). Antes da atualização da Frente 1 os dois eram 10/2026 e
o bug ficava invisível — ele só apareceu quando o extrator baixou a CDA nova.

O teste falha se qualquer notebook referenciar um `cda_fi_YYYYMM` diferente
do mês presente no parquet da CVM. A correção é derivar o mês do parquet (ou
do zip mais recente em `dados/bruto/cvm/`), não digitar a data na célula.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[2]
NOTEBOOKS = sorted((RAIZ / "notebooks").glob("*.ipynb"))
# `cda_fi_202610.zip`, `cda_fi_CONFID_202610.csv`, `cda_fi_BLC_1_202610.csv`:
# o mês pode vir depois do nome do bloco, então o prefixo é tolerante.
REGEX_CDA = re.compile(r"cda_fi_[A-Za-z0-9_]*?(\d{6})\.(?:csv|zip)")


def _mes_do_parquet() -> str:
    """AAAAAMM de `cvm_fundos_titulos.parquet` (fonte do dado divulgado)."""
    cvm = pd.read_parquet(RAIZ / "dados/processado/cvm_fundos_titulos.parquet")
    return pd.Timestamp(cvm.mes.max()).strftime("%Y%m")


def _referencias_cda(nb: Path) -> dict[str, list[int]]:
    """`{AAAAAMM: [células]}` dos meses DIGITADOS no código (não nas saídas)."""
    dados = json.loads(nb.read_text())
    achados: dict[str, list[int]] = {}
    for i, celula in enumerate(dados.get("cells", [])):
        if celula.get("cell_type") != "code":
            continue
        for linha, texto in enumerate(celula.get("source", [])):
            for m in REGEX_CDA.finditer(texto):
                achados.setdefault(m.group(1), []).append(i)
    return achados


def _abre_cda(nb: Path) -> bool:
    """O notebook ainda abre uma CDA (`cda_fi_…`, literal ou f-string)?"""
    dados = json.loads(nb.read_text())
    return any(
        "cda_fi_" in "".join(c.get("source", []))
        for c in dados.get("cells", [])
        if c.get("cell_type") == "code"
    )


def test_notebooks_nao_digitam_um_mes_de_cda_diferente_do_parquet():
    """Mês digitado na célula só vale se for o do dado — e o ideal é derivar.

    Falha com o mês errado (o bug de 16/12/2026). Se o notebook passar a
    derivar o mês do parquet, `_referencias_cda` fica vazio e o teste passa
    sem fazer nada — por isso há um teste-guarda separado garantindo que a
    CDA continue sendo aberta.
    """
    esperado = _mes_do_parquet()
    for nb in NOTEBOOKS:
        for mes, celulas in _referencias_cda(nb).items():
            assert mes == esperado, (
                f"{nb.name} referencia a CDA {mes} (célula(s) {celulas}) mas "
                f"cvm_fundos_titulos.parquet está em {esperado} — a saída "
                "mistura meses; derivar o mês do dado, não digitar na célula"
            )


def test_notebook_da_cvm_ainda_abre_uma_cda():
    """Guarda: o teste acima não pode virar mudo.

    Se `02_beneficiarios.ipynb` deixar de referenciar `cda_fi_` (regex
    quebrada, célula removida), o teste de mês passaria em silêncio.
    """
    alvo = RAIZ / "notebooks/02_beneficiarios.ipynb"
    assert alvo.exists()
    assert _abre_cda(alvo), (
        "02_beneficiarios.ipynb não referencia mais 'cda_fi_' — o teste de "
        "mês perdeu o alvo; ajustar o padrão junto com a célula"
    )


def test_zip_da_cda_no_bruto_e_o_mesmo_do_parquet():
    """O zip em `dados/bruto/cvm/` também tem de ser o do parquet.

    Cobre o caso inverso: extrator atualizado, notebook não (ou zip apagado).
    """
    esperado = _mes_do_parquet()
    zips = sorted((RAIZ / "dados/bruto/cvm").glob("cda_fi_*.zip"))
    assert zips, "nenhum cda_fi_*.zip em dados/bruto/cvm/ — rode o extrator"
    assert any(z.stem.split("_")[-1] == esperado for z in zips), (
        f"nenhum zip da CDA em {esperado}; disponíveis: "
        f"{[z.name for z in zips]}"
    )
