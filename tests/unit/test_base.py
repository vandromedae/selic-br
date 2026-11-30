"""Fase 1 — testes de `src/extratores/base.py` (camada de baixa/cache).

O `base.py` é o alicerce de todos os extratores: parse de cabeçalhos,
metadados de procedência (hash/ETag), revalidação condicional e retry da
API do SGS. Aqui ficam travados os bugs já vistos no projeto:

- `Jan/99` lido como 2099 (regra do `%y` do strptime);
- 304 vindo de requisição incondicional;
- falha de rede se disfarçando de dado (caindo no cache).

Sem rede: tudo com `responses` (mock HTTP) ou puro.
"""
from __future__ import annotations

import socket

import pandas as pd
import pytest
import requests
import responses

from src.extratores import base

URL = "https://api.teste/dados.json"


# ------------------------------------------------------------ ano de 2 dígitos

class TestAnoDeDoisDigitos:
    @pytest.mark.parametrize("yy,esperado", [
        ("99", 1999),   # bug do Jan/99 lido como 2099
        ("26", 2026),
        ("00", 2000),
        ("90", 1990),   # fronteira inferior da janela do projeto
        ("27", 2027),   # limite superior (ano corrente + 1)
    ])
    def test_converte(self, yy, esperado):
        assert base.ano_de_dois_digitos(yy) == esperado

    @pytest.mark.parametrize("yy", [
        "89", "88", "70",   # antes de 1990
        "69", "68",         # regra do %y (1969/2068) — fora da janela do projeto
        "28",               # depois de ano corrente + 1
    ])
    def test_fora_da_janela_falha_ruidosa(self, yy):
        """Antes de 1990 o ano resolve fora da janela — ValueError, não grava
        data absurda em silêncio."""
        with pytest.raises(ValueError, match="fora da janela"):
            base.ano_de_dois_digitos(yy)

    def test_cabecalho_inesperado_falha(self):
        with pytest.raises(ValueError):
            base.ano_de_dois_digitos("x")


# ------------------------------------------------------- cabeçalhos dos anexos

class TestCabecalhos:
    def test_re_mes_casa_jan_24(self):
        m = base.RE_MES.match("jan/24")
        assert m and m.group(1) == "jan" and m.group(2) == "24"
        assert base.RE_MES.match("dez/07")
        assert base.RE_MES.match("Jan/24")  # maiúscula também

    def test_re_mes_nao_casa_outras_formas(self):
        assert not base.RE_MES.match("2007")
        assert not base.RE_MES.match("janeiro/24")
        assert not base.RE_MES.match("jan/2024")

    def test_re_ano_casa_2007(self):
        assert base.RE_ANO.match("2007")
        assert not base.RE_ANO.match("07")
        assert not base.RE_ANO.match("2007a")

    def test_meses_completos(self):
        assert len(base.MESES) == 12
        assert base.MESES["jan"] == 1 and base.MESES["dez"] == 12


# ------------------------------------------------------------ hash e parquet

def test_chave_deterministica():
    a = {"b": 1, "a": [1, 2]}
    b = {"a": [1, 2], "b": 1}          # outra ordem de chaves
    assert base.chave(a) == base.chave(b)
    assert base.chave(a) != base.chave({"a": [1, 3], "b": 1})


def test_parquet_roundtrip(base_tmp):
    df = pd.DataFrame({"x": [1.5, 2.5], "s": ["a", "b"]})
    p = base.salvar_parquet(df, "exemplo")
    assert p == base.PROCESSADO / "exemplo.parquet"
    volta = base.ler_parquet("exemplo")
    pd.testing.assert_frame_equal(volta, df)


def test_ler_parquet_ausente_falha_ruidosa(base_tmp):
    with pytest.raises(FileNotFoundError, match="rode o extrator"):
        base.ler_parquet("nao_existe")


def test_destino_bruto_e_processado(base_tmp):
    assert base._destino("bruto") == base.BRUTO and base.BRUTO.exists()
    assert base._destino("processado") == base.PROCESSADO
    assert base._destino("novo") == base.RAIZ / "dados" / "novo"


def test_ler_cache(base_tmp):
    assert base.ler_cache("nao.zip", "bruto") is None
    p = base.BRUTO / "bruto" / "existe.zip"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(b"x")
    assert base.ler_cache("existe.zip", "bruto") == p


# ------------------------------------------------------------------ metadados

class TestMeta:
    def test_roundtrip(self, base_tmp):
        dest = base.BRUTO / "anexo.zip"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(b"conteudo")
        base.meta_gravar(dest, fonte="STN", url="https://x/y.zip",
                                identificador_publicacao="anexo-2026-11",
                                etag='"abc"', last_modified="Wed, 01 Jan 2025")
        lido = base.meta_ler(dest)
        assert lido["hash_sha256"] == base._sha256(dest)
        assert lido["identificador_publicacao"] == "anexo-2026-11"
        assert lido["etag"] == '"abc"'
        assert lido["url"] == "https://x/y.zip"

    def test_ausente_retorna_none(self, base_tmp):
        assert base.meta_ler(base.BRUTO / "nao_existe.zip") is None

    def test_corrompido_retorna_none(self, base_tmp):
        dest = base.BRUTO / "x.zip"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(b"x")
        (base.BRUTO / "x.zip.meta.json").write_text("{json invalido")
        assert base.meta_ler(dest) is None


# ----------------------------------------------------------------- usar_cache

class TestUsarCache:
    def _cache_valido(self, nome="arq.zip"):
        # _cache_path(nome, "bruto") → BRUTO/bruto/nome (subpasta do cache)
        dest = base.BRUTO / "bruto" / nome
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(b"conteudo do anexo")
        base.meta_gravar(dest, fonte="STN", url="https://x",
                         identificador_publicacao="id")
        return dest

    def test_ausente_falha_ruidosa(self, base_tmp):
        with pytest.raises(FileNotFoundError, match="cache ausente"):
            base.usar_cache("nao_existe.zip", "bruto")

    def test_valido_retorna_caminho(self, base_tmp):
        dest = self._cache_valido()
        assert base.usar_cache("arq.zip", "bruto") == dest

    def test_hash_divergente_falha(self, base_tmp):
        dest = self._cache_valido()
        dest.write_bytes(b"conteudo TROCADO")   # não bate com o hash da meta
        with pytest.raises(RuntimeError, match="corrompido"):
            base.usar_cache("arq.zip", "bruto")

    def test_sem_meta_usa_com_aviso(self, base_tmp, capsys):
        dest = base.BRUTO / "bruto" / "antigo.zip"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(b"copia de coleta antiga")
        assert base.usar_cache("antigo.zip", "bruto") == dest
        assert "sem metadados" in capsys.readouterr().out


# ------------------------------------------------------------ baixar_com_cache

class TestBaixarComCache:
    @responses.activate
    def test_primeira_transferencia_grava_arquivo_e_meta(self, base_tmp, sem_sleep):
        responses.add(responses.GET, URL, json={"v": 1}, status=200,
                      headers={"ETag": '"v1"'})
        p = base.baixar_com_cache(URL, "dados.json", "bruto", fonte="api-teste")
        assert p.read_bytes() == b'{"v": 1}'
        meta = base.meta_ler(p)
        assert meta["hash_sha256"] == base._sha256(p)
        assert meta["etag"] == '"v1"'
        assert meta["identificador_publicacao"] == '"v1"'
        assert meta["fonte"] == "api-teste"
        assert len(responses.calls) == 1

    @responses.activate
    def test_revalidacao_304_mantem_copia_local(self, base_tmp, sem_sleep):
        responses.add(responses.GET, URL, json={"v": 1}, status=200,
                      headers={"ETag": '"v1"'})
        p = base.baixar_com_cache(URL, "dados.json", "bruto")
        original = p.read_bytes()

        responses.add(responses.GET, URL, status=304)
        volta = base.baixar_com_cache(URL, "dados.json", "bruto")

        assert volta == p and p.read_bytes() == original
        assert len(responses.calls) == 2
        # a revalidação foi CONDICIONAL (If-None-Match com o ETag da meta)
        assert responses.calls[1].request.headers.get("If-None-Match") == '"v1"'

    @responses.activate
    def test_revalidacao_com_last_modified_usa_if_modified_since(self, base_tmp, sem_sleep):
        """Sem ETag, a revalidação usa If-Modified-Since (meta do anexo RMD)."""
        responses.add(responses.GET, URL, json={"v": 1}, status=200,
                      headers={"Last-Modified": "Wed, 01 Jan 2025 00:00:00 GMT"})
        base.baixar_com_cache(URL, "dados.json", "bruto")
        responses.add(responses.GET, URL, status=304)
        base.baixar_com_cache(URL, "dados.json", "bruto")
        assert (responses.calls[1].request.headers.get("If-Modified-Since")
                == "Wed, 01 Jan 2025 00:00:00 GMT")

    @responses.activate
    def test_revalidacao_200_grava_nova_versao(self, base_tmp, sem_sleep):
        responses.add(responses.GET, URL, json={"v": 1}, status=200,
                      headers={"ETag": '"v1"'})
        p = base.baixar_com_cache(URL, "dados.json", "bruto")

        responses.add(responses.GET, URL, json={"v": 2}, status=200,
                      headers={"ETag": '"v2"'})
        base.baixar_com_cache(URL, "dados.json", "bruto")

        assert p.read_bytes() == b'{"v": 2}'
        assert base.meta_ler(p)["etag"] == '"v2"'

    @responses.activate
    def test_falha_na_revalidacao_nao_disfarca_de_dado(self, base_tmp, sem_sleep):
        """HTTP 500 na revalidação: erro claro, cache INTACTO — o erro da
        rede nunca vira dado velho (nem silenciosamente)."""
        responses.add(responses.GET, URL, json={"v": 1}, status=200,
                      headers={"ETag": '"v1"'})
        p = base.baixar_com_cache(URL, "dados.json", "bruto")
        antes = p.read_bytes()

        responses.add(responses.GET, URL, status=500)
        with pytest.raises(RuntimeError, match="falha ao revalidar"):
            base.baixar_com_cache(URL, "dados.json", "bruto")

        assert p.read_bytes() == antes
        assert base.meta_ler(p)["etag"] == '"v1"'

    @responses.activate
    def test_cache_sem_meta_retransfere(self, base_tmp, sem_sleep):
        """Cópia anterior aos metadados de procedência: transfere de novo
        (não há ETag para revalidar)."""
        dest = base.BRUTO / "bruto" / "dados.json"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(b"velho")
        responses.add(responses.GET, URL, json={"v": 1}, status=200)
        base.baixar_com_cache(URL, "dados.json", "bruto")
        assert dest.read_bytes() == b'{"v": 1}'
        assert len(responses.calls) == 1  # incondicional, sem If-None-Match
        assert "If-None-Match" not in responses.calls[0].request.headers

    @responses.activate
    def test_force_pula_revalidacao(self, base_tmp, sem_sleep):
        responses.add(responses.GET, URL, json={"v": 1}, status=200,
                      headers={"ETag": '"v1"'})
        base.baixar_com_cache(URL, "dados.json", "bruto")
        responses.add(responses.GET, URL, json={"v": 2}, status=200,
                      headers={"ETag": '"v2"'})
        base.baixar_com_cache(URL, "dados.json", "bruto", force=True)
        assert "If-None-Match" not in responses.calls[1].request.headers

    @responses.activate
    def test_304_para_requisicao_incondicional_erro(self, base_tmp, sem_sleep):
        responses.add(responses.GET, URL, status=304)
        with pytest.raises(RuntimeError, match="incondicional"):
            base.baixar_com_cache(URL, "dados.json", "bruto", force=True)

    @responses.activate
    def test_primeira_transferencia_com_erro_propaga(self, base_tmp, sem_sleep):
        responses.add(responses.GET, URL, status=500)
        with pytest.raises(requests.HTTPError):
            base.baixar_com_cache(URL, "dados.json", "bruto")
        assert not (base.BRUTO / "bruto" / "dados.json").exists()


# --------------------------------------------------------------------- get_json

class TestGetJson:
    @responses.activate
    def test_sucesso(self, sem_sleep):
        responses.add(responses.GET, URL, json=[{"id": 1}], status=200)
        assert base.get_json(URL) == [{"id": 1}]

    @responses.activate
    def test_retry_em_429_depois_sucesso(self, sem_sleep):
        responses.add(responses.GET, URL, status=429)
        responses.add(responses.GET, URL, json={"ok": 1}, status=200)
        assert base.get_json(URL) == {"ok": 1}
        assert len(responses.calls) == 2

    @responses.activate
    def test_429_permanente_falha_apos_tentativas(self, sem_sleep):
        for _ in range(4):
            responses.add(responses.GET, URL, status=429)
        with pytest.raises(RuntimeError, match="falha após 4 tentativas"):
            base.get_json(URL)

    @responses.activate
    def test_503_e_transiente_tambem_renova(self, sem_sleep):
        for _ in range(4):
            responses.add(responses.GET, URL, status=503)
        with pytest.raises(RuntimeError, match="falha após"):
            base.get_json(URL)

    @responses.activate
    def test_ignorar_404_devolve_lista_vazia(self, sem_sleep):
        responses.add(responses.GET, URL, status=404)
        assert base.get_json(URL, ignorar_404=True) == []

    @responses.activate
    def test_404_sem_ignorar_falha(self, sem_sleep):
        for _ in range(4):
            responses.add(responses.GET, URL, status=404)
        with pytest.raises(RuntimeError, match="falha após"):
            base.get_json(URL)

    @responses.activate
    def test_corpo_invalido_falha_apos_tentativas(self, sem_sleep):
        for _ in range(4):
            responses.add(responses.GET, URL, body="nao e json", status=200)
        with pytest.raises(RuntimeError, match="falha após"):
            base.get_json(URL)


# ------------------------------------------------------------------ get (bytes)

@responses.activate
def test_get_devolve_bytes():
    responses.add(responses.GET, URL, body=b"arquivo binario", status=200)
    assert base.get(URL) == b"arquivo binario"


# --------------------------------------------------------------- _ipv4_primeiro

class TestIpv4Primeiro:
    def test_restaura_getaddrinfo_real(self):
        real = socket.getaddrinfo
        with base._ipv4_primeiro():
            assert socket.getaddrinfo is not real
        assert socket.getaddrinfo is real

    def test_ordenacao_ipv4_na_frente(self, monkeypatch):
        """O wrapper só REORDENA (IPv4 à frente); não força — continua
        funcionando em rede IPv6-only."""
        def fake(host, port, *args, **kwargs):
            return [
                (socket.AF_INET6, socket.SOCK_STREAM, 6, "", ("2606:4700::1", port)),
                (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("104.16.0.1", port)),
            ]
        monkeypatch.setattr(socket, "getaddrinfo", fake)
        with base._ipv4_primeiro():
            res = socket.getaddrinfo("host.teste", 443)
            assert [r[0] for r in res] == [socket.AF_INET, socket.AF_INET6]
        assert socket.getaddrinfo is fake  # restaurado ao valor anterior
