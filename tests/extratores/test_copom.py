"""Fase 5 — extrator do Copom com HTTP simulado.

Cobre `_url_para`, `_datas_candidatas`, `_numeros_candidatos`,
`validar_pares`, `_candidatas_faltantes`, `_checa_url` e `descobrir`
com respostas fake (`responses`) — nenhum probe real sai da máquina.

O `descobrir` usa ThreadPoolExecutor; nos testes ele é substituído por um
executor serial para que os mocks fiquem determinísticos.
"""
from __future__ import annotations

import json
import re
from concurrent.futures import Future
from datetime import date, timedelta

import pytest
import requests
import responses

from src.extratores import copom

# Pares fake de 2021: todas quartas-feiras, dentro do jitter (±3 dias)
# do calendário padrão — o formato real do portal.
PARES_2021: dict[int, date] = {
    236: date(2021, 1, 27),
    237: date(2021, 3, 17),
    238: date(2021, 4, 28),
    239: date(2021, 6, 16),
    240: date(2021, 8, 4),
    241: date(2021, 9, 15),
    242: date(2021, 11, 3),
    243: date(2021, 12, 8),
}
RE_ATA = re.compile(r"Copom(\d+)-not(\d{8})(\d+)\.pdf$")


class SerialExecutor:
    """Substitui o ThreadPoolExecutor do `descobrir` — serial e síncrono."""

    def __init__(self, max_workers=None):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def submit(self, fn, *args, **kwargs):
        f = Future()
        try:
            f.set_result(fn(*args, **kwargs))
        except BaseException as exc:  # noqa: BLE001 — repassa ao testador
            f.set_exception(exc)
        return f


@pytest.fixture
def copom_tmp(tmp_path, monkeypatch):
    """Índice e cache do Copom redirecionados para o tmp + executor serial."""
    d = tmp_path / "copom"
    monkeypatch.setattr(copom, "BRUTO_COPOM", d)
    monkeypatch.setattr(copom, "INDICE", d / "indice.json")
    monkeypatch.setattr(copom, "ThreadPoolExecutor", SerialExecutor)
    return d


def _resposta_ata(validos: dict[int, date] = PARES_2021):
    """Callback HEAD: 200 só para os pares (num, data) válidos.

    Corpo vazio: `requests.head` rejeita resposta com conteúdo
    (ChunkedEncodingError viraria False silencioso em _checa_url).
    """
    def cb(request):
        m = RE_ATA.search(request.url)
        if m:
            num, ymd = int(m.group(1)), int(m.group(2))
            d = validos.get(num)
            if d is not None and int(f"{d:%Y%m%d}") == ymd:
                return (200, {}, b"")
        return (404, {}, b"")
    return cb


# ------------------------------------------------------------------ URLs e datas

class TestUrlPara:
    def test_padrao(self):
        url = copom._url_para(236, date(2021, 1, 20))
        assert url == (copom.URL_ATAS +
                       "/Copom236-not20210120236.pdf")

    def test_maiusculo(self):
        url = copom._url_para(230, date(2020, 5, 6), maiusculo=True)
        assert url.endswith("/COPOM230-not20200506230.pdf")
        assert "Copom" not in url.rsplit("/", 1)[-1]


class TestDatasCandidatas:
    def test_56_datas_no_ano_com_jitter(self):
        datas = copom._datas_candidatas(2021)
        assert len(datas) == 56          # 8 bases × 7 dias (±3)
        assert datas == sorted(set(datas))
        assert all(d.year == 2021 for d in datas)
        bases = {date(2021, m, d) for d, m in copom.DIAS_PADRAO}
        assert all(min(abs((d - b).days) for b in bases) <= 3
                   for d in datas)

    def test_fora_do_jitter_nao_e_candidata(self):
        # 20/01/2021 (236ª real) está fora do jitter de 28/01 — por isso
        # a descoberta precisa da interpolação de _candidatas_faltantes
        assert date(2021, 1, 20) not in copom._datas_candidatas(2021)

    def test_datas_fora_do_ano_descartadas(self):
        # 01/01 ± 3 cruzaria o ano: só datas do próprio ano entram
        datas = copom._datas_candidatas(2021)
        assert date(2020, 12, 31) not in datas


class TestNumerosCandidatos:
    def test_2021_comeca_na_236(self):
        assert copom._numeros_candidatos(2021) == list(range(236, 244))

    def test_sequencia_por_ano(self):
        assert copom._numeros_candidatos(2026) == list(range(276, 284))

    def test_antes_do_inicio_vazio(self):
        assert copom._numeros_candidatos(2020) == []


def test_janela():
    j = copom._janela(date(2021, 6, 16), 2)
    assert j == [date(2021, 6, d) for d in range(14, 19)]


# ------------------------------------------------------------ validar_pares

def _pares_ok() -> dict[int, str]:
    # validar_pares e _candidatas_faltantes trabalham com chaves int
    return {k: v.isoformat() for k, v in PARES_2021.items()}


class TestValidarPares:
    def test_indice_consistente_passa(self):
        copom.validar_pares(_pares_ok())   # não levanta

    def test_vazio_falha(self):
        with pytest.raises(ValueError, match="nenhum par"):
            copom.validar_pares({})

    def test_conflito_de_data_registrado(self):
        with pytest.raises(ValueError, match="conflitantes"):
            copom.validar_pares(_pares_ok(),
                                [(237, "2021-03-17", "2021-03-24")])

    def test_buraco_no_sequencial(self):
        p = _pares_ok()
        del p[240]
        with pytest.raises(ValueError, match="buracos"):
            copom.validar_pares(p)

    def test_data_fora_de_quarta(self):
        p = _pares_ok()
        p[236] = "2021-01-26"              # terça
        with pytest.raises(ValueError, match="quarta-feira"):
            copom.validar_pares(p)

    def test_datas_duplicadas(self):
        p = _pares_ok()
        p[237] = p[236]
        with pytest.raises(ValueError, match="duplicadas"):
            copom.validar_pares(p)

    def test_ano_fechado_com_7_reunioes(self):
        p = _pares_ok()
        del p[243]
        with pytest.raises(ValueError, match="7 reuniões"):
            copom.validar_pares(p)

    def test_ano_corrente_aceita_1_a_8(self):
        hoje = date.today()
        d = date(hoje.year, 1, 1)
        while d.weekday() != 2:            # primeira quarta do ano
            d += timedelta(days=1)
        copom.validar_pares({999: d.isoformat()})   # não levanta


# ------------------------------------------------- _candidatas_faltantes

class TestCandidatasFaltantes:
    def test_interpola_entre_pares_confirmados(self):
        pares = {236: "2021-01-27", 238: "2021-04-28"}
        cands = copom._candidatas_faltantes(pares, list(range(236, 244)))
        nums = {n for n, _ in cands}
        assert 237 in nums                 # interpolado entre 236 e 238
        assert 236 not in nums and 238 not in nums   # confirmados não sondam
        # interpolado ~13/03/2021, janela ±12 dias
        meio = date(2021, 3, 13)
        assert any(abs((d - meio).days) <= 12 for n, d in cands if n == 237)

    def test_extrapola_para_tras_com_passo_medio(self):
        pares = {240: "2021-08-04"}
        cands = copom._candidatas_faltantes(pares, list(range(236, 244)))
        # 239: base = 04/08 − 50 dias = 15/06, janela ±10
        alvo = date(2021, 6, 15)
        assert any(n == 239 and abs((d - alvo).days) <= 10
                   for n, d in cands)


# ------------------------------------------------------------- _checa_url

class TestChecaUrl:
    URL = copom._url_para(236, date(2021, 1, 27))

    @responses.activate
    def test_200_existe(self):
        responses.add(responses.HEAD, self.URL, status=200)
        assert copom._checa_url(self.URL) is True
        assert len(responses.calls) == 1

    @responses.activate
    def test_404_nao_existe_sem_get_fallback(self):
        responses.add(responses.HEAD, self.URL, status=404)
        assert copom._checa_url(self.URL) is False
        assert len(responses.calls) == 1   # não tenta GET em 404

    @responses.activate
    def test_403_faz_dupla_checa_com_get(self):
        responses.add(responses.HEAD, self.URL, status=403)
        responses.add(responses.GET, self.URL, status=200)
        assert copom._checa_url(self.URL) is True

    @responses.activate
    def test_405_get_tambem_404(self):
        responses.add(responses.HEAD, self.URL, status=405)
        responses.add(responses.GET, self.URL, status=404)
        assert copom._checa_url(self.URL) is False

    @responses.activate
    def test_erro_de_rede_vira_false(self):
        responses.add(responses.HEAD, self.URL,
                      body=requests.ConnectionError("sem rede"))
        assert copom._checa_url(self.URL) is False


# --------------------------------------------------------------- descobrir

class TestDescobrir:
    @responses.activate
    def test_descobrir_ano_inteiro_com_respostas_fake(self, copom_tmp):
        responses.add_callback(responses.HEAD,
                               re.compile(re.escape(copom.URL_ATAS) + "/.*"),
                               callback=_resposta_ata())
        pares = copom.descobrir(ano_inicio=2021, ano_fim=2021)
        assert pares == {n: d.isoformat() for n, d in PARES_2021.items()}
        assert len(responses.calls) >= 448      # 8 nºs × 56 datas
        gravado = json.loads(copom.INDICE.read_text())
        assert gravado == {str(k): v.isoformat()
                           for k, v in sorted(PARES_2021.items())}

    @responses.activate
    def test_indice_existente_nao_e_resondado(self, copom_tmp):
        """Índice completo: as sondagens do ano (datas erradas) retornam 404
        e os pares já confirmados são devolvidos sem alteração."""
        copom_tmp.mkdir(parents=True, exist_ok=True)
        copom.INDICE.write_text(json.dumps(
            {str(k): v.isoformat() for k, v in PARES_2021.items()}))
        responses.add_callback(responses.HEAD,
                               re.compile(re.escape(copom.URL_ATAS) + "/.*"),
                               callback=_resposta_ata({}))  # portal "fora"
        pares = copom.descobrir(ano_inicio=2021, ano_fim=2021)
        assert pares == {n: d.isoformat() for n, d in PARES_2021.items()}
        assert len(responses.calls) >= 440      # datas erradas sondadas

    @responses.activate
    def test_ano_incompleto_nao_grava_indice(self, copom_tmp):
        """7 de 8 reuniões em ano fechado: validação recusa e o índice
        NÃO é gravado (a próxima rodada reprocessa)."""
        sete = {n: d for n, d in PARES_2021.items() if n != 243}
        responses.add_callback(responses.HEAD,
                               re.compile(re.escape(copom.URL_ATAS) + "/.*"),
                               callback=_resposta_ata(sete))
        with pytest.raises(ValueError, match="7 reuniões"):
            copom.descobrir(ano_inicio=2021, ano_fim=2021)
        assert not copom.INDICE.exists()

    @responses.activate
    def test_nenhum_par_falha_ruidosa(self, copom_tmp):
        responses.add_callback(responses.HEAD,
                               re.compile(re.escape(copom.URL_ATAS) + "/.*"),
                               callback=lambda req: (404, {}, b""))
        with pytest.raises(ValueError, match="nenhum par"):
            copom.descobrir(ano_inicio=2021, ano_fim=2021)
        assert not copom.INDICE.exists()
