"""Fase 5 — smoke real por fonte (fora do padrão: pytest -m rede).

Uma requisição mínima por extrator para detectar mudança de layout/API
que os mocks não veem. Rodo junto no CI mensal:
    pytest -m rede
"""
from __future__ import annotations

from datetime import date

import pytest

from src.extratores import base, copom, cvm, focus, ibge, rmd, sgs, tesouro

pytestmark = pytest.mark.rede


def test_sgs_responde():
    dados = sgs._baixar_janela(13522, "01/01/2024", "31/03/2024")
    assert isinstance(dados, list) and dados
    assert {"data", "valor"} <= set(dados[0])


def test_focus_olinda_responde():
    # $top=1: uma linha só basta para provar o entityset vivo
    focus.TOP = 1
    try:
        regs = focus._odata(
            "ExpectativasMercadoAnuais",
            "Indicador eq 'IPCA' and DataReferencia ge '2040'",
            orderby="Data,DataReferencia,IndicadorDetalhe")
    finally:
        focus.TOP = 5000
    assert isinstance(regs, list)
    if regs:
        assert "Indicador" in regs[0]


def test_ibge_sidra_responde():
    dados = ibge.baixar()
    assert isinstance(dados, list) and len(dados) > 100
    assert "D3C" in dados[1]          # 1ª linha é o cabeçalho


def test_copom_ata_236_existe():
    url = copom._url_para(236, date(2021, 1, 20))
    assert copom._checa_url(url) is True


def test_tesouro_ckan_descobre_recursos():
    rec = tesouro._descobrir_url(
        "estoque-da-divida-publica-federal")
    assert "xlsx" in rec and rec["xlsx"].startswith("http")


def test_cvm_indice_de_meses():
    meses = cvm._descobrir_meses()
    assert meses and all(len(m) == 6 and m.isdigit() for m in meses)


def test_rmd_pagina_publica():
    html = base.get(rmd.RMD_PAGE, timeout=45)
    assert html and len(html) > 1000
