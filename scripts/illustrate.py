"""Build the five manuscript plates from a checked Julia replay."""

import argparse
import json
from hashlib import sha256
from io import BytesIO
from math import comb, sqrt

import matplotlib as mpl
import numpy as np
from coin_checks import PAPER, REPLAY, check, load
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.lines import Line2D

INK, RED, LIGHT_RED = "#111111", "#ad1515", "#ff7777"
GREY, GRID, WHITE = "#484848", "#dadada", "#ffffff"
mpl.rcParams.update({"font.family": "DejaVu Sans", "text.usetex": False})


def label(fig, x, y, s, size=10, color=INK, bold=False, align="left"):
    fig.text(
        x,
        y,
        s,
        ha=align,
        va="center",
        color=color,
        fontsize=size,
        weight="bold" if bold else "normal",
    )


def page(section, title, note, cover=False):
    fig = Figure(figsize=(7.2, 7.8), dpi=250, facecolor=INK if cover else WHITE)
    FigureCanvasAgg(fig)
    label(fig, 0.05, 0.953, section, 10, LIGHT_RED if cover else RED, True)
    fig.add_artist(
        Line2D([0.05, 0.95], [0.922, 0.922], color=LIGHT_RED if cover else RED,
               lw=0.9, transform=fig.transFigure)
    )
    label(fig, 0.05, 0.885, title, 21, WHITE if cover else INK, True)
    label(fig, 0.05, 0.825, note, 10.3, WHITE if cover else GREY)
    return fig


def axis(fig, box, dark=False):
    ax = fig.add_axes(box, facecolor="none")
    for side in ax.spines.values():
        side.set_visible(False)
    ax.tick_params(length=0, pad=5, colors=WHITE if dark else GREY, labelsize=9)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=GRID, lw=0.65)
    return ax


def footer(fig, first, second):
    fig.add_artist(
        Line2D([0.05, 0.95], [0.14, 0.14], color=GRID, lw=1, transform=fig.transFigure)
    )
    label(fig, 0.05, 0.093, first, 11, INK, True)
    label(fig, 0.05, 0.043, second, 9.4, GREY)


def density(x, a, b):
    return (a + b - 1) * comb(a + b - 2, a - 1) * x ** (a - 1) * (1 - x) ** (b - 1)


def cover(r):
    a, b = map(int, r["posterior"])
    p, _, lo, hi = r["inferred"]
    n, k = r["count"], r["successes"]
    fig = page(
        "GNN    /    JULIA    /    RXINFER",
        "One bias, many tosses",
        f"{n} Bernoulli observations   /   one shared parameter   /   conjugate update",
        True,
    )
    cols = int(np.ceil(sqrt(n * 1.25)))
    y = np.array(list(r["observations"])) == "1"
    j = np.arange(n)
    ax = fig.add_axes([0.04, 0.365, 0.535, 0.405], facecolor="none")
    ax.set_aspect("equal")
    ax.set_axis_off()
    # Different marks preserve the outcome distinction in a grayscale print.
    ax.scatter(j[y] % cols, -(j[y] // cols), color=LIGHT_RED, s=43, lw=0)
    ax.scatter(j[~y] % cols, -(j[~y] // cols), edgecolors=WHITE, facecolors="none",
               marker="s", s=30, lw=0.9)
    label(fig, 0.62, 0.723, f"●  {k}  successes", 15, LIGHT_RED, True)
    label(fig, 0.62, 0.661, f"□  {n - k}  failures", 15, WHITE, True)
    label(fig, 0.62, 0.56, "POSTERIOR MEAN", 10, WHITE, True)
    label(fig, 0.62, 0.485, f"{p:.4f}", 25, LIGHT_RED, True)
    label(fig, 0.62, 0.406, f"{a} / {a + b}   ·   Beta({a}, {b})", 11, WHITE)
    label(fig, 0.05, 0.306, "POSTERIOR DENSITY", 10, WHITE, True)
    label(
        fig,
        0.95,
        0.306,
        f"95% interval    {lo:.3f} – {hi:.3f}",
        10,
        LIGHT_RED,
        True,
        "right",
    )
    ax = axis(fig, [0.06, 0.092, 0.88, 0.178], True)
    x = np.linspace(0.65, 0.83, 500)
    d = density(x, a, b)
    ax.fill_between(x, d, where=(x >= lo) & (x <= hi), color=LIGHT_RED, alpha=0.74)
    ax.plot(x, d, color=WHITE, lw=1.6)
    ax.axvline(p, color=WHITE, lw=1, ls="--")
    ax.set(xlim=(x[0], x[-1]), yticks=[], xticks=np.arange(0.66, 0.83, 0.04))
    return fig


def sequence(r):
    fig = page(
        "01    /    SUFFICIENT STATISTICS",
        "What does order change?",
        "Reversing the sequence changes early beliefs while preserving the endpoint.",
    )
    a, b = map(int, r["prior"])
    y = np.array(list(r["observations"]), dtype=int)
    n = len(y)
    idx = np.arange(n + 1)
    ax = axis(fig, [0.13, 0.44, 0.81, 0.30])
    for order, color, name in ((y, INK, "Observed order"), (y[::-1], RED, "Reversed")):
        means = (a + np.r_[0, np.cumsum(order)]) / (a + b + idx)
        ax.plot(idx, means, lw=1.55, color=color, label=name,
                ls="--" if name == "Reversed" else "-")
    ax.set(xlim=(0, n))
    ax.set_xlabel("Tosses incorporated", color=GREY)
    ax.set_ylabel("Posterior mean", color=GREY)
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    k = int(y.sum())
    for x, title, value, note in (
        (0.05, "PRIOR", f"Beta({a}, {b})", "Shape parameters"),
        (0.35, "OBSERVATIONS", f"+{k}   +{n - k}", "Successes and failures"),
        (0.69, "POSTERIOR", f"Beta({a + k}, {b + n - k})", "Same counts either way"),
    ):
        label(fig, x, 0.309, title, 9.5, INK, True)
        label(fig, x, 0.251, value, 15, INK, True)
        label(fig, x, 0.199, note, 9, GREY)
    footer(
        fig,
        "The two paths end at the same belief.",
        "For a fixed coin bias, the count of successes and the sample size are sufficient.",
    )
    return fig


def posterior(r):
    fig = page(
        "02    /    INFERENCE CHECK",
        "Do the two calculations agree?",
        "The same observations enter RxInfer and the conjugate calculation.",
    )
    _, _, lo, hi = r["inferred"]
    a, b = map(int, r["posterior"])
    x = np.linspace(0.65, 0.83, 500)
    ax = axis(fig, [0.125, 0.487, 0.815, 0.248])
    d = density(x, a, b)
    ax.fill_between(x, d, where=(x >= lo) & (x <= hi), color=LIGHT_RED, alpha=0.58)
    ax.plot(x, d, color=INK, lw=2)
    ax.axvline(r["bias"], color=RED, ls="--", lw=1.5)
    ax.set(xlim=(x[0], x[-1]), xticks=np.arange(0.66, 0.83, 0.04))
    ax.set_ylabel("Beta density", color=GREY)
    ax.text(
        r["bias"] + 0.004,
        max(d) * 0.85,
        f"Simulated bias\n{r['bias']:.2f}",
        fontsize=9,
        color=RED,
        weight="bold",
    )
    label(
        fig,
        0.53,
        0.413,
        "Coin bias     /     shading marks the central 95% interval",
        9,
        GREY,
        align="center",
    )
    for col, title in enumerate(["Mean", "Std. dev.", "2.5%", "97.5%"]):
        label(fig, 0.345 + 0.17 * col, 0.347, title, 9, GREY, True, "center")
    for pos, key, title, color in (
        (0.281, "inferred", "RxInfer", INK),
        (0.211, "analytic", "Conjugacy", RED),
    ):
        label(fig, 0.05, pos, title, 11, color, True)
        for col, value in enumerate(r[key]):
            label(
                fig,
                0.345 + 0.17 * col,
                pos,
                f"{value:.6f}",
                10.2,
                color,
                True,
                "center",
            )
    footer(
        fig,
        "The mean, spread and both quantiles agree at this precision.",
        "The central interval contains 95% of posterior mass. Its repeated-sample coverage is untested.",
    )
    return fig


def predictive(r):
    fig = page(
        "03    /    PREDICTIVE COUNTS",
        "The next batch shares one bias",
        "A forecast that integrates uncertainty spreads more mass into the tails.",
    )
    m, p = r["horizon"], r["analytic"][0]
    x = np.arange(m + 1)
    plug = np.array([comb(m, j) * p**j * (1 - p) ** (m - j) for j in range(m + 1)])
    law = np.array(r["predictive"])
    sd = sqrt(m * p * (1 - p))
    radius = 4 * sd
    ax = axis(fig, [0.132, 0.415, 0.81, 0.34])
    ax.bar(x, law, 0.84, color=INK, label="Beta-binomial")
    ax.plot(x, plug, color=RED, marker="o", ms=3.2, lw=1.4, label="Fixed mean")
    ax.set_xlim(m * p - radius, m * p + radius)
    ax.set_xlabel(f"Successes in {m} future tosses   /   central range", color=GREY)
    ax.set_ylabel("Probability", color=GREY)
    ax.legend(frameon=False, fontsize=9)
    ratio = 1 + (m - 1) / (sum(r["posterior"]) + 1)
    for x0, title, value, color in (
        (0.05, "COMMON MEAN", f"{m * p:.2f}", INK),
        (0.36, "FIXED BIAS SD", f"{sd:.2f}", RED),
        (0.68, "PREDICTIVE SD", f"{sd * sqrt(ratio):.2f}", INK),
    ):
        label(fig, x0, 0.272, title, 9, color, True)
        label(fig, x0, 0.209, value, 18, color, True)
    footer(
        fig,
        f"The predictive count variance is {ratio:.3f} times the fixed-bias variance.",
        "Conditional independence at a given bias leaves positive dependence after averaging.",
    )
    return fig


def information(r):
    fig = page(
        "04    /    EXPECTED INFORMATION",
        "What can another batch teach?",
        "Average the posterior-to-current KL over the predictive count distribution.",
    )
    sizes = np.asarray(r["sizes"])
    gains = np.asarray(r["gains"])
    ax = axis(fig, [0.14, 0.49, 0.80, 0.255])
    ax.plot(sizes, gains, color=INK, marker="o", ms=5, lw=2)
    ax.set(xlim=(0, sizes.max() + 10), ylim=(0, max(gains) * 1.10))
    ax.set_ylabel("Expected KL (nats)", color=GREY)
    ax.set_xlabel("Number of future tosses", color=GREY)
    label(fig, 0.05, 0.352, "AVERAGE INFORMATION PER TOSS", 9.5, RED, True)
    for y, size in zip(
        (0.299, 0.24, 0.181), (1, r["horizon"], int(sizes[-1])), strict=True
    ):
        gain = float(gains[sizes == size][0] / size)
        label(fig, 0.05, y, f"m = {size}", 10, INK, True)
        fig.add_artist(
            Line2D(
                [0.2, 0.2 + 0.51 * gain / gains[0]],
                [y, y],
                transform=fig.transFigure,
                lw=9,
                solid_capstyle="butt",
                color=RED,
            )
        )
        label(fig, 0.95, y, f"{gain:.6f} nats", 10, RED, True, "right")
    footer(
        fig,
        "Total expected gain grows while average gain per toss falls.",
        "This is a property of the specified observation model. It assigns no reward to an action.",
    )
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = load()
    check(data)
    folder = PAPER / "figures"
    if not args.check:
        folder.mkdir(exist_ok=True)
    payloads, hashes = {}, {}
    for make in (cover, sequence, posterior, predictive, information):
        stream = BytesIO()
        make(data).savefig(
            stream, format="png", metadata={"Software": "ActInf_RxInfer"}
        )
        payloads[make.__name__ + ".png"] = stream.getvalue()
        hashes[make.__name__] = sha256(stream.getvalue()).hexdigest()
    record = {"inputs": sha256(REPLAY.read_bytes()).hexdigest(), "images": hashes}
    payloads["hashes.json"] = (
        json.dumps(record, indent=2, sort_keys=True) + "\n"
    ).encode()
    for name, value in payloads.items():
        dest = folder / name
        if args.check:
            if not dest.is_file() or dest.read_bytes() != value:
                raise SystemExit(f"Display differs from the checked replay: {name}")
        else:
            dest.write_bytes(value)
    print(
        "Checked the five paper illustrations"
        if args.check
        else "Wrote five illustrations"
    )


if __name__ == "__main__":
    main()
