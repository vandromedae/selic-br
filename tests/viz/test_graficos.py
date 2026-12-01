"""Fase 6 — desempilhar (src/viz/graficos).

O helper mede as caixas reais dos rótulos com o renderer Agg e sobe o
rótulo de cima até garantir folga vertical, sem tocar em título/legenda
nem ultrapassar o topo dos eixos. É ele que deixa `06_decisoes_selic`
sem "SOBREPOSIÇÃO" no checa_figuras (degraus planos da Selic).
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_agg import FigureCanvasAgg  # noqa: E402

from src.viz.graficos import desempilhar  # noqa: E402


def _caixa(fig, t):
    FigureCanvasAgg(fig)
    fig.canvas.draw()
    return t.get_window_extent(fig.canvas.get_renderer())


def _sobreposicao_px2(a, b) -> float:
    x0 = max(a.x0, b.x0); x1 = min(a.x1, b.x1)
    y0 = max(a.y0, b.y0); y1 = min(a.y1, b.y1)
    return max(0, x1 - x0) * max(0, y1 - y0)


class TestDesempilhar:
    def test_rotulos_colididos_sao_afastados(self):
        fig, ax = plt.subplots()
        a = ax.annotate("a", (1.0, 5.0), textcoords="offset points",
                        xytext=(0, 7), ha="center")
        b = ax.annotate("b", (1.0, 5.1), textcoords="offset points",
                        xytext=(0, 7), ha="center")
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        assert _sobreposicao_px2(_caixa(fig, a), _caixa(fig, b)) > 25

        ajustes = desempilhar(fig, ax)

        assert ajustes > 0
        ba, bb = _caixa(fig, a), _caixa(fig, b)
        assert _sobreposicao_px2(ba, bb) == 0
        assert bb.y0 - ba.y1 >= 4  # folga vertical (5 px - folga de medida)
        plt.close(fig)

    def test_figura_limpa_nao_mexe_em_nada(self):
        fig, ax = plt.subplots()
        a = ax.annotate("a", (1.0, 3.0), textcoords="offset points",
                        xytext=(0, 7), ha="center")
        b = ax.annotate("b", (8.0, 7.0), textcoords="offset points",
                        xytext=(0, 7), ha="center")
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)

        assert desempilhar(fig, ax) == 0
        assert a.get_position() == (0, 7)
        assert b.get_position() == (0, 7)
        plt.close(fig)

    def test_titulo_e_legenda_nao_sao_tocados(self):
        fig, ax = plt.subplots()
        ax.set_title("titulo fixo")
        ax.plot([1, 2], label="legenda fixa")
        ax.legend()
        pos_titulo_antes = ax.title.get_position()
        pos_legenda_antes = ax.get_legend().get_texts()[0].get_position()
        # rótulo colidido no meio dos eixos (folga para subir)
        ax.annotate("x", (1.5, 5.0), textcoords="offset points",
                    xytext=(0, 7), ha="center")
        ax.annotate("y", (1.5, 5.05), textcoords="offset points",
                    xytext=(0, 7), ha="center")
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)

        desempilhar(fig, ax)

        assert ax.title.get_position() == pos_titulo_antes
        assert ax.get_legend().get_texts()[0].get_position() == pos_legenda_antes
        plt.close(fig)

    def test_nao_ultrapassa_o_topo_dos_eixos(self):
        """Sem folga no alto, o rótulo de cima não sobe (não invade o título)."""
        fig, ax = plt.subplots()
        a = ax.annotate("a", (1.0, 9.0), textcoords="offset points",
                        xytext=(0, 7), ha="center")
        b = ax.annotate("b", (1.0, 9.1), textcoords="offset points",
                        xytext=(0, 7), ha="center")
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        antes = b.get_position()

        desempilhar(fig, ax)

        topo = _caixa(fig, ax).y1
        assert b.get_position() == antes  # subir invadiria o topo: bloqueado
        assert _caixa(fig, b).y1 <= topo  # e os dois seguem dentro dos eixos
        assert _caixa(fig, a).y1 <= topo
        plt.close(fig)

    def test_somente_offset_points_e_movivel(self):
        """Anotação em coordenadas de dados não é reposicionável (ignorada)."""
        fig, ax = plt.subplots()
        dados = ax.annotate("d", (1.0, 5.0), xytext=(1.0, 5.05))
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        antes = dados.get_position()

        ajustes = desempilhar(fig, ax)

        assert ajustes == 0  # par mutável inexistente: nada a fazer
        assert dados.get_position() == antes
        plt.close(fig)
