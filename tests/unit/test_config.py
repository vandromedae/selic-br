r"""Fase 2 — testes de `src/config.py` (régua `TEMAS`, recorte e autor).

O `config.py` é a fonte única das regras editoriais: a MESMA régua de
indexação de `TEMAS` alimenta `src/processa/atas_copom.py` e
`src/processa/discursos.py` (comparar os dois corpora sem tradução entre
vocabulários), e `FOCO_TEMA`/`FOCO_AUTOR` definem o recorte do corpus de
discursos. Um defeito aqui silenciosamente perde frases do índice — foi
o que aconteceu nos 5 bugs travados abaixo (achados pela auditoria da
própria Fase 2, 11/2026):

1. `risco fiscal` (singular) nunca casava — `fiscais?` só aceitava o
   plural errado ("fiscai"/"fiscalis");
2. `prêmio de risco` nunca casava — `\w*` exigia UMA palavra no meio;
3. `guerras comerciais` nunca casava — o plural português é "comerciais";
4. `a dívida pública.` no fim da frase não casava — o espaço antes do
   grupo opcional era obrigatório;
5. `tarifas de energia` escapava do lookahead — sem `\b` antes do
   negative lookahead, o backtracking voltava para "tarifa" (sem o "s").

Offline e puro: nada aqui toca dados versionados.
"""
from __future__ import annotations

import re
from datetime import date

import pytest

from src import config
from src.config import (
    FOCO_AUTOR,
    FOCO_TEMA,
    LIMIAR_RUIDO,
    MARCADORES_SLIDE,
    NOME_AUTOR_1,
    NOME_AUTOR_2,
    REGEX_FONTE,
    TEMAS,
)

# ------------------------------------------------------------------ estrutura

TEMAS_ESPERADOS = {
    "juro real", "juro real ex ante", "risco fiscal", "credibilidade",
    "histórico de desencontro", "surpresa inflacionária", "câmbio",
    "meta de inflação", "mercado financeiro", "risco externo",
}


class TestEstrutura:
    def test_exatamente_os_dez_temas(self):
        """Trava o conjunto de temas: renomear/remover um aqui quebra o
        parquet regenerado (coluna `tema` muda de vocabulário)."""
        assert set(TEMAS) == TEMAS_ESPERADOS

    def test_padroes_compilam_e_nao_vazios(self):
        for nome, padrao in TEMAS.items():
            assert isinstance(padrao, str) and padrao, nome
            re.compile(padrao, re.I)  # levanta erro se inválido

    def test_nenhum_padrao_casa_string_vazia(self):
        for nome, padrao in TEMAS.items():
            assert not re.search(padrao, "", re.I), nome

    def test_swap_nao_e_tema(self):
        """README: "swap" = 0 nas 47 atas — o tema foi removido do índice
        (o derivativo cambial não é citado; "preços de swaps" é outro
        padrão, do mercado financeiro)."""
        assert "swap" not in TEMAS
        # isolado, "swap" não cai em NENHUM tema
        assert [t for t in TEMAS if re.search(TEMAS[t], "swap", re.I)] == []


def bate(tema: str, texto: str) -> bool:
    return re.search(TEMAS[tema], texto, re.I) is not None


# ------------------------------------------------------------ casos positivos

POSITIVOS = [
    # juro real
    ("juro real", "os juros reais estão elevados"),
    ("juro real", "taxa real de juros"),
    ("juro real", "aperto monetário em termos reais"),
    ("juro real", "juros reais ex ante"),          # tbm casa com ex ante
    # juro real ex ante
    ("juro real ex ante", "juros reais ex ante"),
    ("juro real ex ante", "Selic real ex-ante"),
    ("juro real ex ante", "juro real ex-ante"),
    # risco fiscal (2 casos são regressão dos bugs 1 e 4)
    ("risco fiscal", "risco fiscal elevado"),       # regressão #1
    ("risco fiscal", "riscos fiscais"),
    ("risco fiscal", "dominância fiscal"),
    ("risco fiscal", "sustentabilidade fiscal"),
    ("risco fiscal", "déficit público"),
    ("risco fiscal", "a dívida pública brasileira"),
    ("risco fiscal", "a dívida pública."),          # regressão #4
    ("risco fiscal", "contas públicas"),
    ("risco fiscal", "despesas públicas"),
    ("risco fiscal", "política fiscal"),
    # credibilidade
    ("credibilidade", "credibilidade do BC"),
    ("credibilidade", "expectativas desancoradas"),
    ("credibilidade", "expectativas ancoradas"),
    # histórico de desencontro
    ("histórico de desencontro", "sequência de surpresas"),
    ("histórico de desencontro", "viradas inesperadas na inflação"),
    ("histórico de desencontro", "historicamente alto"),
    # surpresa inflacionária
    ("surpresa inflacionária", "surpresas inflacionárias"),
    ("surpresa inflacionária", "a inflação veio acima do esperado"),
    ("surpresa inflacionária", "o dado desconfirmou as projeções"),
    # câmbio
    ("câmbio", "câmbio"),
    ("câmbio", "taxa cambial"),
    # meta de inflação
    ("meta de inflação", "regime de metas"),
    ("meta de inflação", "meta de inflação"),
    ("meta de inflação", "redor da meta"),
    ("meta de inflação", "cumprimento da meta"),
    # mercado financeiro (2 casos são regressão do bug 2)
    ("mercado financeiro", "curva de juros"),
    ("mercado financeiro", "derivativos"),
    ("mercado financeiro", "mercado de futuros"),
    ("mercado financeiro", "prêmio de risco"),              # regressão #2
    ("mercado financeiro", "prêmio soberano de risco"),     # regressão #2
    ("mercado financeiro", "Focus"),
    # risco externo (2 casos são regressão do bug 3)
    ("risco externo", "cenário internacional"),
    ("risco externo", "guerra"),
    ("risco externo", "guerras comerciais"),       # regressão #3
    ("risco externo", "guerra comercial"),
    ("risco externo", "pandemia"),
    ("risco externo", "tarifa comercial"),
]


@pytest.mark.parametrize("tema,texto", POSITIVOS,
                         ids=[f"{t}-{i}" for i, (t, _) in enumerate(POSITIVOS)])
def test_casa(tema, texto):
    assert bate(tema, texto), f"{tema!r} deveria casar {texto!r}"


# ------------------------------------------------------------ casos negativos

NEGATIVOS = [
    ("juro real", "juros nominais"),
    ("juro real ex ante", "juros reais"),          # sem "ex ante"
    ("risco fiscal", "fiscal"),                    # palavra isolada
    ("risco fiscal", "risco creditício"),
    ("credibilidade", "reputação"),
    ("histórico de desencontro", "recorrência de choques"),
    ("surpresa inflacionária", "surpresa positiva"),
    ("meta de inflação", "metas"),
    ("mercado financeiro", "mercado de trabalho"),
    ("risco externo", "cenário nacional"),
    # regressão #5: a exclusão "tarifa de energia/luz" (interno, não externo)
    ("risco externo", "tarifa de energia"),
    ("risco externo", "tarifas de energia"),
    ("risco externo", "tarifa de luz"),
    ("risco externo", "tarifas de luz"),
]


@pytest.mark.parametrize("tema,texto", NEGATIVOS,
                         ids=[f"{t}-{i}" for i, (t, _) in enumerate(NEGATIVOS)])
def test_nao_casa(tema, texto):
    assert not bate(tema, texto), f"{tema!r} NÃO deveria casar {texto!r}"


def test_tarifa_de_energia_fora_de_qualquer_tema():
    """Regressão #5 cruzada: a frase inteira não pode vazar para nenhum
    tema (o README/documentação diz que luz é assunto interno)."""
    for tema in TEMAS:
        assert not re.search(TEMAS[tema], "tarifa de energia", re.I), tema


# -------------------------------------------------- regressões documentadas

class TestRegressoesFase2:
    """Os 5 defeitos achados pela auditoria da Fase 2 — cada teste impede
    a reintrodução silenciosa do padrão que perdia frases."""

    def test_bug1_risco_fiscal_singular(self):
        assert bate("risco fiscal", "risco fiscal")
        assert bate("risco fiscal", "riscos fiscais")
        # o padrão antigo "fiscais?" casava só formas inexistentes
        assert not re.search(r"ris[ck]os? fiscais?", "risco fiscal", re.I)

    def test_bug2_premio_de_risco(self):
        assert bate("mercado financeiro", "prêmio de risco")
        assert bate("mercado financeiro", "prêmio soberano de risco")
        # o padrão antigo "prêmio \w* de risco" exigia dois espaços
        assert not re.search(r"prêmio \w* de risco", "prêmio de risco", re.I)

    def test_bug3_guerras_comerciais(self):
        assert bate("risco externo", "guerras comerciais")
        # o padrão antigo "comercial(?:is)?" casaria "comercialis"
        assert not re.search(r"guerras? comercial(?:is)?", "guerras comerciais",
                             re.I)

    def test_bug4_divida_publica_no_fim_da_frase(self):
        assert bate("risco fiscal", "a dívida pública")
        assert bate("risco fiscal", "a dívida pública.")
        assert bate("risco fiscal", "a dívida pública bruta")  # grupo opcional

    def test_bug5_tarifas_de_energia_escapavam_do_lookahead(self):
        for frase in ("tarifa de energia", "tarifas de energia",
                      "tarifa de luz", "tarifas de luz"):
            assert not bate("risco externo", frase), frase
        # a tarifa COMERCIAL continua entrando
        assert bate("risco externo", "tarifa comercial")
        assert bate("risco externo", "tarifas comerciais")


# ------------------------------------------------- credibilidade sem duplicação

class TestCredibilidadeSemDuplicacao:
    r"""`\bancorad`: sem o `\b`, "ancorad\w*" casa "desancorada" por
    substring e a mesma frase contaria DUAS vezes no índice."""

    def test_desancoradas_conta_uma_vez(self):
        acha = re.findall(TEMAS["credibilidade"], "expectativas desancoradas",
                          re.I)
        assert len(acha) == 1

    def test_ancoradas_conta_uma_vez(self):
        acha = re.findall(TEMAS["credibilidade"], "expectativas ancoradas",
                          re.I)
        assert len(acha) == 1

    def test_duas_formas_na_mesma_frase_contam_duas(self):
        acha = re.findall(TEMAS["credibilidade"],
                          "expectativas desancoradas ancoradas", re.I)
        assert len(acha) == 2


# ------------------------------------------------------------------ autor

class TestNomeAutor:
    def test_padrao_1_com_virgula(self):
        titulo = ("Apresentação do Diretor de Política Econômica, "
                  "Bruno Serra, na Reunião do Copom")
        m = NOME_AUTOR_1.search(titulo)
        assert m and m.group(1) == "Bruno Serra"

    def test_padrao_1_discurso_completo(self):
        titulo = ("Discurso do Diretor de Política Econômica, "
                  "Bruno Serra Fernandes, no Seminário")
        m = NOME_AUTOR_1.search(titulo)
        assert m and m.group(1) == "Bruno Serra Fernandes"

    def test_padrao_2_presidente_sem_virgula(self):
        titulo = "Apresentação do Presidente Roberto Campos Neto no evento"
        m = NOME_AUTOR_2.search(titulo)
        assert m and m.group(1) == "Roberto Campos Neto"

    def test_padrao_2_diretora_feminina(self):
        titulo = "Apresentação da Diretora Fernanda Guardado na cena"
        m = NOME_AUTOR_2.search(titulo)
        assert m and m.group(1) == "Fernanda Guardado"

    def test_nome_minusculo_nao_casa(self):
        """Nomes no título são MAIÚSCULAS — minúsculo não é autor."""
        titulo = "Apresentação do diretor, bruno serra, na cena"
        assert NOME_AUTOR_1.search(titulo) is None
        assert NOME_AUTOR_2.search(titulo) is None

    def test_cargo_sem_nome_nao_casa(self):
        """"Presidente da República" é cargo, não nome — não pode virar
        autor do discurso."""
        titulo = "Apresentação do Presidente da República no evento"
        assert NOME_AUTOR_1.search(titulo) is None
        assert NOME_AUTOR_2.search(titulo) is None


# ---------------------------------------------------------------- recorte foco

def no_foco(titulo: str) -> bool:
    """Espelha o recorte de `extratores/discursos.py`: tema E autor."""
    return bool(FOCO_TEMA.search(titulo)) and bool(FOCO_AUTOR.search(titulo))


class TestFoco:
    def test_titulo_dentro_do_recorte(self):
        assert no_foco("Divulgação do Relatório de Política Monetária")
        assert no_foco("Discurso do Presidente sobre a Selic")
        assert no_foco("Reunião do Copom com o Diretor")

    def test_titulo_somente_tema_fora(self):
        """Exige os DOIS critérios — tema monetário sem autoridade fica
        fora (o recorte é uma escolha documentada, não o corpus inteiro)."""
        assert FOCO_TEMA.search("Reunião do Copom")
        assert not FOCO_AUTOR.search("Reunião do Copom")
        assert not no_foco("Reunião do Copom")

    def test_titulo_somente_autor_fora(self):
        assert FOCO_AUTOR.search("Palestra do Diretor")
        assert not FOCO_TEMA.search("Palestra do Diretor")
        assert not no_foco("Palestra do Diretor")

    def test_titulo_fora_do_recorte(self):
        assert not no_foco("Seminário de educação")
        assert not no_foco("Oficina de literatura")


# ------------------------------------------------------- parâmetros auxiliares

class TestParametros:
    def test_limiar_ruido(self):
        assert LIMIAR_RUIDO == 0.40  # calibração: 0,40→44/25 nos trechos

    def test_regex_fonte(self):
        assert REGEX_FONTE.search("Fonte: BCB")
        assert REGEX_FONTE.search("fonte: BCB")
        assert not REGEX_FONTE.search("Fontes do estudo")

    def test_marcadores_slide(self):
        assert "•" in MARCADORES_SLIDE

    def test_max_ano_alcanca_o_ano_corrente(self):
        """A varredura dos discursos precisa chegar até hoje: quando o
        calendário virar e `MAX_ANO` não for atualizado, este teste falha
        antes de o README afirmar um corpus desatualizado."""
        assert config.MAX_ANO >= date.today().year


# --------------------------------------------- fonte única (requisito de design)

def test_mesma_regua_para_atas_e_discursos():
    """`TEMAS` é a MESMA régua nos dois módulos (import do config, não
    cópia) — comparar corpora sem tradução entre vocabulários."""
    from src.processa import atas_copom, discursos

    assert atas_copom.TEMAS is TEMAS
    assert discursos.TEMAS is TEMAS
