"""Helpers gráficos compartilhados (notebooks + app Streamlit)."""

from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parents[2]
FIGS = RAIZ / "viz" / "figs"

# paleta consistente por dtype
AZUL = "#1f77b4"
VERMELHO = "#d62728"
VERDE = "#2ca02c"
LARANJA = "#ff7f0e"
ROXO = "#9467bd"
MARROM = "#8c564b"
CINZA = "#7f7f7f"

CORES_DETENTOR = {
    "Instituições Financeiras": "#d62728",
    "Fundos de Investimento": "#ff7f0e",
    "Previdência": "#1f77b4",
    "Não-residentes": "#9467bd",
    "Tesouro Direto": "#2ca02c",
    "Seguradoras": "#8c564b",
    "Governo": "#7f7f7f",
    "Outros": "#bcbd22",
}


def estilo() -> None:
    mpl.rcParams.update({
        "figure.figsize": (10, 5),
        "figure.dpi": 110,
        "savefig.dpi": 150,
        "font.size": 11,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.grid": True,
        "grid.alpha": 0.3,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.axisbelow": True,
        "legend.frameon": False,
    })


def salvar(fig, nome: str) -> Path:
    """Salva figura em viz/figs/{nome}.png e retorna o caminho."""
    FIGS.mkdir(parents=True, exist_ok=True)
    destino = FIGS / f"{nome}.png"
    fig.tight_layout()
    fig.savefig(destino, bbox_inches="tight")
    plt.close(fig)
    print(f"fig -> {destino.relative_to(RAIZ)}")
    return destino


def desempilhar(fig, ax, folga_px: float = 5.0, max_iter: int = 12) -> int:
    """Afasta rótulos de `ax` que colidem, medindo as caixas reais em pixels.

    Só reposiciona `Annotation`s criadas com `textcoords="offset points"`
    (título e legenda não são tocados): a cada rodada mede as caixas com o
    renderer Agg e sobe o rótulo de cima o suficiente para garantir
    `folga_px` de separação vertical entre vizinhos, sem passar do topo dos
    eixos (onde ficaria o título). Útil em séries com degraus planos, em que
    rótulos lado a lado encostam mesmo com o mesmo deslocamento fixo.

    Devolve o número de ajustes feitos; 0 significa que nada colidia.
    """
    from matplotlib.backends.backend_agg import FigureCanvasAgg

    ajustes = 0
    for _ in range(max_iter):
        FigureCanvasAgg(fig)  # canvas Agg => get_renderer() garantido
        fig.canvas.draw()
        ren = fig.canvas.get_renderer()
        mutaveis = [t for t in ax.texts
                    if getattr(t, "get_anncoords", lambda: None)() == "offset points"]
        caixas = [(t, t.get_window_extent(renderer=ren))
                  for t in mutaveis + [ax.title]
                  + (list(ax.get_legend().get_texts()) if ax.get_legend() else [])]
        topo = ax.get_window_extent(renderer=ren).y1 - 2
        feito = False
        for i in range(len(caixas)):
            for j in range(len(caixas)):
                if i == j:
                    continue
                ta, a = caixas[i]
                tb, b = caixas[j]
                # só o rótulo de cima (b) sobe; título/legenda não mudam
                if tb not in mutaveis or b.y0 < a.y0:
                    continue
                ox = min(a.x1, b.x1) - max(a.x0, b.x0)
                oy = min(a.y1, b.y1) - max(a.y0, b.y0)
                if ox <= -folga_px or oy <= -folga_px:
                    continue  # separados na horizontal ou na vertical
                sobe_px = oy + folga_px  # px que b precisa subir
                if b.y1 + sobe_px > topo:
                    continue  # b já encostou no topo dos eixos
                x, y = tb.get_position()
                tb.set_position((x, y + sobe_px * 72 / fig.dpi))
                ajustes += 1
                feito = True
                break  # mede de novo antes de mexer em outro rótulo
            if feito:
                break
        if not feito:
            break
    return ajustes
