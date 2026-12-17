"""Descoberta do anexo do RMD — regressão do 405 no HEAD.

O thot (`thot-arquivos.tesouro.gov.br`) passou a responder
`405 Method Not Allowed` com `allow: GET` para `HEAD` (observado em
16/12/2026). O extrator usava só `HEAD`, então a descoberta do anexo
mensal falhava com "nenhum anexo RMD novo encontrado" mesmo com o
anexo publicado — e o erro sugeria "portal em manutenção", que era
outra causa.

O que se garante aqui: com `HEAD` recusado, `_location()` faz o
fallback para `GET` sem seguir o redirect e devolve o `Location`,
que é de onde vem a URL do ZIP.
"""
from __future__ import annotations

import pytest
import responses

from src.extratores import rmd

THOT = "https://thot-arquivos.tesouro.gov.br/publicacao-anexo/"
LOC = ("https://cdn.tesouro.gov.br/sistemas-internos/apex/producao/sistemas/"
       "thot/arquivos/publicacoes/56137_1773677/anexos/29569_940811/"
       "Anexo%20RMD_Setembro_26.zip")


@responses.activate
def test_location_faz_fallback_para_get_quando_head_e_405():
    """HEAD 405 -> GET 303 -> Location devolvida (sem baixar o ZIP)."""
    responses.add(responses.HEAD, THOT + "29569", status=405,
                  headers={"Allow": "GET"})
    responses.add(responses.GET, THOT + "29569", status=303,
                  headers={"Location": LOC})

    assert rmd._location(THOT + "29569") == LOC
    assert responses.calls[0].request.method == "HEAD"
    assert responses.calls[1].request.method == "GET"


@responses.activate
def test_location_continua_com_head_quando_funciona():
    """O caminho original (HEAD 302 + Location) segue igual."""
    responses.add(responses.HEAD, THOT + "29569", status=302,
                  headers={"Location": LOC})
    assert rmd._location(THOT + "29569") == LOC
    assert len(responses.calls) == 1          # não gastou um GET à toa


@responses.activate
def test_location_sem_redirect_e_404_devolve_none():
    """Sem Location (200/404) não há o que baixar: None, sem exceção."""
    responses.add(responses.HEAD, THOT + "29570", status=200)
    responses.add(responses.GET, THOT + "29570", status=404)
    assert rmd._location(THOT + "29570") is None


@responses.activate
def test_descobrir_prefere_anexo_rmd_no_html_da_pagina():
    """Caminho 1: a página do RMD lista `publicacao-anexo/<id>`; o id
    precisa apontar para ZIP com 'rmd' no nome, senão é descartado."""
    html = b'<a href="/publicacao-anexo/29569">RMD</a>'
    responses.add(responses.GET, rmd.RMD_PAGE, status=200, body=html)
    responses.add(responses.HEAD, THOT + "29569", status=405,
                  headers={"Allow": "GET"})
    responses.add(responses.GET, THOT + "29569", status=303,
                  headers={"Location": LOC})
    assert rmd.descobrir_anexo() == (29569, LOC)


@responses.activate
def test_descobrir_erro_claro_quando_nada_e_rmd(monkeypatch):
    """Página fora do ar + sonda sem nenhum ZIP de RMD: erro explícito,
    não silêncio nem um anexo de outra publicação no lugar."""
    responses.add(responses.GET, rmd.RMD_PAGE, status=500)
    monkeypatch.setattr(rmd, "_ids_conhecidos", lambda: [29569])
    monkeypatch.setattr(rmd, "_location", lambda _u, **_kw: None)
    with pytest.raises(RuntimeError, match="nenhum anexo RMD novo encontrado"):
        rmd.descobrir_anexo()


@responses.activate
def test_sonda_ultrapassa_espacamento_mensal_dos_ids(monkeypatch):
    """Os ids do thot intercalam publicações de outras áreas: entre o RMD
    de set/26 (29569) e o de out/26 (29772) há 203 ids. A sonda antiga
    parava em base+120 e nunca via o anexo novo; agora ela precisa ir
    além disso e parar sozinha depois de uma sequência longa sem RMD.
    """
    conhecido, novo = 29569, 29569 + 203
    chamadas: list[int] = []

    def _fake(url, **_kw):
        pid = int(url.rsplit("/", 1)[1])
        chamadas.append(pid)
        if pid in (conhecido, novo):
            return f"https://cdn.example/Anexo%20RMD_X_{pid}.zip"
        return None

    monkeypatch.setattr(rmd, "_ids_conhecidos", lambda: [conhecido])
    monkeypatch.setattr(rmd, "_location", _fake)

    assert rmd.descobrir_anexo() == (novo, f"https://cdn.example/Anexo%20RMD_X_{novo}.zip")
    # varredura limitada: parou logo após o último acerto, sem ir até o fim
    assert max(chamadas) < novo + rmd.SONDA_FOLGA + 10


@responses.activate
def test_sonda_para_quando_nao_ha_nada_novo(monkeypatch):
    """Sem anexo novo: a sonda devolve o próprio último conhecido (é a
    comparação de id em `baixar()` que diz se há publicação nova) e para
    logo depois dele — não varre a janela inteira à toa."""
    conhecido = 29569
    chamadas: list[int] = []

    def _fake(url, **_kw):
        pid = int(url.rsplit("/", 1)[1])
        chamadas.append(pid)
        return ("https://cdn.example/Anexo%20RMD_Setembro_26.zip"
                if pid == conhecido else None)

    monkeypatch.setattr(rmd, "_ids_conhecidos", lambda: [conhecido])
    monkeypatch.setattr(rmd, "_location", _fake)
    assert rmd._sonda_anexo(conhecido) == (
        conhecido, "https://cdn.example/Anexo%20RMD_Setembro_26.zip")
    # o próprio id conhecido conta como acerto, então a parada vem depois
    # de SONDA_FOLGA ids seguidos sem RMD — não na ponta da janela
    assert len(chamadas) == rmd.SONDA_FOLGA + 1
    assert len(chamadas) < rmd.SONDA_JANELA
