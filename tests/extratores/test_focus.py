"""Fase 5 — extrator Focus (OData/Olinda) com HTTP simulado.

Cobre a paginação de `_odata` (página única, $skip, vazio, página
repetida, formato inválido, retry de 500) e as validações de
`processar_anuais` (baseCalculo ausente, duplicatas).
"""
from __future__ import annotations

import json
import re
from urllib.parse import unquote

import pandas as pd
import pytest
import responses

from src.extratores import focus

ENDPOINT = "ExpectativasMercadoAnuais"
BASE_URL = focus.BASE + "/" + ENDPOINT


@pytest.fixture
def sem_sleep(monkeypatch):
    """Zera os sleeps de página/retry do _odata (0,3s–8s por chamada)."""
    monkeypatch.setattr(focus.time, "sleep", lambda _s: None)


def _pagina(valor: list[dict], next_link: str | None = None) -> dict:
    corpo: dict = {"value": valor}
    if next_link:
        corpo["@odata.nextLink"] = next_link
    return corpo


def _reg(i: int) -> dict:
    return {"Indicador": "IPCA", "Data": f"2026-01-{i:02d}",
            "DataReferencia": "2026", "Media": 4.0 + i}


class TestOdata:
    @responses.activate
    def test_pagina_unica_sem_next_link(self, sem_sleep):
        """$top/$skip: página vazia encerra (não 'lote menor que $top')."""
        responses.add(responses.GET, BASE_URL,
                      json=_pagina([_reg(1), _reg(2)]))
        # 1ª chamada: lote cheio; 2ª ($skip=2): vazia -> fim
        responses.add(responses.GET, BASE_URL, json=_pagina([]))
        regs = focus._odata(ENDPOINT)
        assert len(regs) == 2
        assert len(responses.calls) == 2
        # a 2ª requisição levou $skip=2 (o lote da 1ª)
        assert "$skip=2" in responses.calls[1].request.url

    @responses.activate
    def test_vazio_devolve_lista_sem_erro(self, sem_sleep):
        responses.add(responses.GET, BASE_URL, json=_pagina([]))
        assert focus._odata(ENDPOINT) == []
        assert len(responses.calls) == 1

    @responses.activate
    def test_pagina_repetida_erro_claro(self, sem_sleep):
        """Servidor ignorou $skip: mesmo lote de novo -> RuntimeError
        (não loop infinito acumulando duplicatas)."""
        lote = [_reg(1), _reg(2)]
        responses.add(responses.GET, BASE_URL, json=_pagina(lote))
        responses.add(responses.GET, BASE_URL, json=_pagina(lote))
        with pytest.raises(RuntimeError, match="página repetida"):
            focus._odata(ENDPOINT)

    @responses.activate
    def test_resposta_fora_do_formato(self, sem_sleep):
        responses.add(responses.GET, BASE_URL,
                      json={"error": "algo mudou no Olinda"})
        with pytest.raises(RuntimeError, match="fora do formato"):
            focus._odata(ENDPOINT)

    @responses.activate
    def test_valor_nao_e_lista(self, sem_sleep):
        responses.add(responses.GET, BASE_URL, json={"value": {"x": 1}})
        with pytest.raises(RuntimeError, match="fora do formato"):
            focus._odata(ENDPOINT)

    @responses.activate
    def test_corpo_nao_e_json(self, sem_sleep):
        responses.add(responses.GET, BASE_URL, body="<html>502</html>",
                      status=200, content_type="text/html")
        with pytest.raises(RuntimeError, match="fora do formato"):
            focus._odata(ENDPOINT)

    @responses.activate
    def test_retry_de_500(self, sem_sleep):
        """500 transiente: 4 tentativas com backoff; a 3ª funciona."""
        responses.add(responses.GET, BASE_URL, status=500)
        responses.add(responses.GET, BASE_URL, status=503)
        responses.add(responses.GET, BASE_URL, json=_pagina([_reg(1)]))
        responses.add(responses.GET, BASE_URL, json=_pagina([]))
        regs = focus._odata(ENDPOINT)
        assert len(regs) == 1
        assert len(responses.calls) == 4

    @responses.activate
    def test_500_persistente_erro_apos_4_tentativas(self, sem_sleep):
        for _ in range(4):
            responses.add(responses.GET, BASE_URL, status=500)
        with pytest.raises(Exception, match="500"):
            focus._odata(ENDPOINT)
        assert len(responses.calls) == 4

    @responses.activate
    def test_next_link_do_servidor_e_seguido(self, sem_sleep):
        """Se o Olinda devolver @odata.nextLink, ele manda na paginação.

        Fluxo: BASE ($skip=0) -> nextLink -> seg -> volta ao BASE com
        $skip=2 -> página vazia -> fim. O callback distingue por query
        porque o responses reutiliza registros da mesma URL.
        """
        seg = focus.BASE + "/ExpectativasMercadoAnuaisNext?$skiptoken=abc"

        def cb(request):
            u = request.url
            if "skiptoken=abc" in u:
                return (200, {}, json.dumps(_pagina([_reg(2)])).encode())
            if "$skip=0" in u:
                return (200, {},
                        json.dumps(_pagina([_reg(1)],
                                           next_link=seg)).encode())
            return (200, {}, json.dumps(_pagina([])).encode())
        responses.add_callback(responses.GET,
                               re.compile(r"https://olinda\.bcb\.gov\.br/.*"),
                               callback=cb)
        regs = focus._odata(ENDPOINT)
        assert len(regs) == 2
        assert "skiptoken=abc" in responses.calls[1].request.url

    @responses.activate
    def test_teto_de_paginas(self, sem_sleep, monkeypatch):
        """MAX_PAGINAS contra loop infinito: teto estourado -> erro."""
        monkeypatch.setattr(focus, "MAX_PAGINAS", 2)
        # servidor devolve lote sempre novo (nunca vazio, nunca repetido)
        i = 0
        while i < 10:
            responses.add(responses.GET, BASE_URL,
                          json=_pagina([{"Indicador": "IPCA",
                                         "n": str(i)}]))
            i += 1
        with pytest.raises(RuntimeError, match="teto"):
            focus._odata(ENDPOINT)


class TestProcessarAnuais:
    def _linhas(self) -> list[dict]:
        return [
            {"Indicador": "IPCA", "Data": "2026-01-15",
             "DataReferencia": "2027", "Media": 4.1, "Mediana": 4.0,
             "Minimo": 3.5, "Maximo": 5.0, "DesvioPadrao": 0.3,
             "baseCalculo": "100", "numeroRespondentes": 30},
            {"Indicador": "IPCA", "Data": "2026-01-16",
             "DataReferencia": "2027", "Media": 4.2, "Mediana": 4.1,
             "Minimo": 3.6, "Maximo": 5.1, "DesvioPadrao": 0.4,
             "baseCalculo": "100", "numeroRespondentes": 31},
        ]

    @staticmethod
    def _cb(linhas: list[dict]):
        """Só o filtro do IPCA com $skip=0 devolve linhas; o resto, vazio."""
        def cb(request):
            u = unquote(request.url)
            if "eq 'IPCA'" in u and "$skip=0" in u:
                return (200, {}, json.dumps(_pagina(linhas)).encode())
            return (200, {}, json.dumps(_pagina([])).encode())
        return cb

    @responses.activate
    def test_ok(self, base_tmp, sem_sleep):
        responses.add_callback(responses.GET, BASE_URL,
                               callback=self._cb(self._linhas()))
        out = focus.processar_anuais()
        df = pd.read_parquet(out)
        assert out.name == "focus_anuais.parquet"
        assert len(df) == 2
        assert df.data_pesquisa.dtype.kind == "M"
        assert df.data_referencia.tolist() == [2027, 2027]
        assert df.base_calculo.tolist() == ["100", "100"]
        assert df.respondentes.tolist() == [30, 31]

    @responses.activate
    def test_sem_base_calculo_falha(self, base_tmp, sem_sleep):
        linhas = [dict(self._linhas()[0], baseCalculo=None)]
        responses.add_callback(responses.GET, BASE_URL,
                               callback=self._cb(linhas))
        with pytest.raises(ValueError, match="baseCalculo ausente"):
            focus.processar_anuais()

    @responses.activate
    def test_duplicata_falha(self, base_tmp, sem_sleep):
        linhas = [self._linhas()[0], dict(self._linhas()[0])]
        responses.add_callback(responses.GET, BASE_URL,
                               callback=self._cb(linhas))
        with pytest.raises(ValueError, match="duplicatas"):
            focus.processar_anuais()
