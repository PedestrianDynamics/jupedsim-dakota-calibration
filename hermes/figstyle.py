"""Shared figure style for the note: seaborn whitegrid theme, DejaVu Sans,
despined axes with light panel frames, dimgrey ticks and annotations, white
legend boxes, colourblind-safe palette. Every plot script calls apply() once,
then panel(ax) per axes and legend(ax, ...) for legends."""
import matplotlib.pyplot as plt
import seaborn as sns

# ColorBrewer RdYlBu picks (colourblind-safe) and a cubehelix ramp
RED, ORANGE, YELLOW, BLUE = "#d73027", "#fc8d59", "#fee090", "#4575b4"
CUBE = sns.cubehelix_palette(6, rot=-0.25, light=0.7).as_hex()
ACCENT = "#bd0c0c"
GREY = "dimgrey"
LEGEND = dict(frameon=True, facecolor="white", framealpha=0.8, edgecolor="lightgrey", labelcolor=GREY)


def apply():
    sns.set_theme(font_scale=1.0, style="whitegrid", font="DejaVu Sans")
    plt.rcParams.update({
        "figure.dpi": 150,
        "axes.titlecolor": GREY, "axes.labelcolor": GREY, "axes.titlelocation": "left",
        "axes.titlesize": 11, "axes.labelsize": 10, "axes.titlepad": 7,
        "xtick.color": GREY, "ytick.color": GREY, "xtick.labelsize": 9.5, "ytick.labelsize": 9.5,
        "legend.fontsize": 9, "legend.title_fontsize": 9,
    })


def panel(ax, frame=True, grid=False):
    """Despined axes with a light frame and no tick marks."""
    if grid:
        ax.grid(True, color="0.9", lw=0.8)
    else:
        ax.grid(False)
    ax.tick_params(axis="both", which="both", length=0, labelcolor=GREY)
    sns.despine(ax=ax, left=True, bottom=True)
    if frame:
        ax.patch.set_edgecolor("lightgrey"); ax.patch.set_linewidth(0.8)


def letter(i):
    """Bold panel label '(a)', '(b)', ... for titles."""
    return r"$\bf{(" + chr(ord("a") + i) + r")}$  "


def legend(ax, *args, **kw):
    return ax.legend(*args, **{**LEGEND, **kw})


def note(fig, text, x=0.99, y=0.99, **kw):
    """Figure-level insight annotation, top right by default."""
    return fig.text(x, y, text, ha="right", va="top", fontsize=9, color=GREY, style="italic", **kw)


def save(fig, path, dpi=150):
    """PDF and PNG next to each other, tight bounding box."""
    p = str(path).rsplit(".", 1)[0]
    fig.savefig(p + ".png", dpi=dpi, bbox_inches="tight")
    fig.savefig(p + ".pdf", dpi=dpi, bbox_inches="tight")
