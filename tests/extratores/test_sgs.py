"""Fase 5 — extrator SGS com payload pequeno simulado.

A API do BCB é mockada com `responses`: janelas de 5 anos (mensais) e
ano a ano (diárias), parse das datas `%d/%m/%Y`, resposta vazia e a
mescla com o parquet existente no `main()`.
"""
from __future__ import annotations

import json
import re
from urllib.parse import parse_qs, urlparse

import pandas as pd
import pytest
import responses

from src.extratores import sgs

RE_SGS = re.compile(r"https://api\.bcb\.gov\.br/dados/serie/bcdata\.sgs\."
                    r"\d+/dados.*")


def _payload_por_janela(request):
    """Devolve uma linha datada da própria dataInicial da janela."""
    ini = parse_qs(urlparse(request.url).query).get(
        "dataInicial", ["01/01/2002"])[0]
    return (200, {}, json.dumps(
        [{"data": ini, "valor": "1.5"}]).encode())


class TestFimDe:
    def test_ano_passado(self):
        assert sgs._fim_de(2020) == "31/12/2020"

    def test_ano_corrente_para_hoje(self):
        from datetime import date
        assert sgs._fim_de(date.today().year) == date.today().strftime(
            "%d/%m/%Y")

    def test_ano_futuro_tambem_para_hoje(self):
        from datetime import date
        assert sgs._fim_de(date.today().year + 3) == date.today().strftime(
            "%d/%m/%Y")


class TestBaixarSerie:
    @responses.activate
    def test_mensal_pagina_por_janela_de_5_anos(self, sem_sleep):
        """Séries mensais: janelas de 5 anos (2002–2026 → 5 requisições)."""
        responses.add_callback(responses.GET, RE_SGS,
                               callback=_payload_por_janela)
        df = sgs.baixar_serie(13522)          # ipca_12m (freq "M")
        assert len(responses.calls) == 5      # 2002, 07, 12, 17, 22
        assert len(df) == 5
        assert df.serie.unique().tolist() == ["ipca_12m"]
        assert df.codigo_sgs.unique().tolist() == [13522]
        assert df.data.dtype.kind == "M"
        assert df.valor.dtype.kind == "f"
        assert df.data.min() == pd.Timestamp("2002-01-01")
        # datas vindas de %d/%m/%Y, não do formato ISO da API
        assert df.data.dt.day.max() == 1

    @responses.activate
    def test_diaria_pagina_ano_a_ano(self, sem_sleep):
        responses.add_callback(responses.GET, RE_SGS,
                               callback=_payload_por_janela)
        df = sgs.baixar_serie(432)            # meta Selic (freq "D")
        assert len(responses.calls) == 25     # 2002..2026, ano a ano
        assert len(df) == 25
        assert df.serie.unique().tolist() == ["meta_selic_copom"]

    @responses.activate
    def test_304_sem_validador_contorna_sem_formato(self, sem_sleep):
        """Anomalia real da API (16/12/2026): `formato=json` devolveu
        304 Not Modified com corpo vazio para uma requisição SEM
        If-None-Match/If-Modified-Since — as janelas 2018 e 2019 da série 1
        ficaram presas nisso e derrubavam o extrator inteiro. Sem o
        parâmetro opcional a mesma janela responde 200 com JSON idêntico;
        o extrator deve cair para essa variação de URL e entregar os dados.
        """
        def _janela(request):
            if "formato=json" in request.url:
                return (304, {}, b"")        # corpo vazio, sem validador
            return (200, {}, json.dumps(
                [{"data": "02/01/2018", "valor": "3.2697"}]).encode())

        responses.add_callback(responses.GET, RE_SGS, callback=_janela)
        registros = sgs._baixar_janela(1, "01/01/2018", "31/12/2018")
        assert registros == [{"data": "02/01/2018", "valor": "3.2697"}]
        # a primeira requisição (com formato=json) foi feita e falhou;
        # a segunda, sem o parâmetro, é a que respondeu
        urls = [c.request.url for c in responses.calls]
        assert "formato=json" in urls[0] and "formato=json" not in urls[1]

    @responses.activate
    def test_resposta_vazia_falha_ruidosa(self, sem_sleep):
        """404 (série inexistente na janela) em todas as respostas: erro
        claro, não um parquet vazio."""
        responses.add(responses.GET, RE_SGS, status=404)
        with pytest.raises(ValueError, match="resposta vazia"):
            sgs.baixar_serie(13522)


class TestMain:
    @responses.activate
    def test_mescla_com_o_que_ja_existe(self, base_tmp, sem_sleep):
        """Baixar só uma série não apaga as outras do parquet; as linhas
        da série baixada são substituídas (não acumulam duplicatas)."""
        existente = pd.DataFrame([
            {"data": pd.Timestamp("2020-12-31"), "codigo_sgs": 432,
             "serie": "meta_selic_copom", "descricao": "velha",
             "valor": 0.02},
            {"data": pd.Timestamp("2021-12-31"), "codigo_sgs": 13522,
             "serie": "ipca_12m", "descricao": "velha ipca",
             "valor": 99.9},
        ])
        from src.extratores import base
        base.salvar_parquet(existente, "sgs")

        responses.add_callback(responses.GET, RE_SGS,
                               callback=_payload_por_janela)
        sgs.main(codigos=[13522])

        df = pd.read_parquet(base.PROCESSADO / "sgs.parquet")
        assert set(df.serie) == {"meta_selic_copom", "ipca_12m"}
        # linha velha de ipca_12m substituída; Selic preservada
        ipca = df[df.serie == "ipca_12m"]
        assert len(ipca) == 5 and 99.9 not in ipca.valor.tolist()
        selic = df[df.serie == "meta_selic_copom"]
        assert len(selic) == 1 and selic.iloc[0].valor == 0.02
