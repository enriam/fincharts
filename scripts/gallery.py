"""Render a self-contained gallery and check financial artists across styles (Agg)."""

from argparse import ArgumentParser
from base64 import b64encode
from html import escape
from io import BytesIO
from itertools import pairwise
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import FillBetweenPolyCollection, PathCollection
from matplotlib.colors import BoundaryNorm
from matplotlib.container import BarContainer
from matplotlib.figure import Figure

import fincharts as fc
from fincharts.calculations import length_depth_drawdowns, withdrawal_rates

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "build/gallery"
DEFAULT_CSV = Path(__file__).with_name("yearly_returns.csv")


def load_returns(path: Path) -> pd.Series:
    """Read consecutive annual nominal returns expressed as decimal fractions."""
    if not path.is_file():
        raise FileNotFoundError(
            f"Missing {path}. Supply a CSV with Year and Nominal columns (see docs/gallery.md)."
        )
    data = pd.read_csv(
        path,
        usecols=["Year", "Nominal"],
        dtype={"Year": "string", "Nominal": "float64"},
    )
    years = data["Year"]
    if (
        not years.str.fullmatch(r"[0-9]{4}", na=False).all()
        or not years.astype(int).diff().iloc[1:].eq(1).all()
    ):
        raise ValueError(
            "Year must contain consecutive four-digit years in ascending order"
        )
    if (
        len(data) < 22
        or not np.isfinite(data["Nominal"]).all()
        or (data["Nominal"] <= -1).any()
    ):
        raise ValueError(
            "The gallery needs at least 22 finite annual returns above -100%"
        )
    return pd.Series(data["Nominal"].to_numpy(), index=pd.PeriodIndex(years, freq="Y"))


# The application owns the palette and the Matplotlib properties it needs.
APPLICATION_STYLE: dict[str, Any] = {
    "use_default_style": False,
    "palette": {
        "positive": "#00665B",
        "positive_secondary": "#72B6A9",
        "negative": "#A13551",
        "negative_secondary": "#DA8BA0",
    },
    "title_kw": {"loc": "left", "size": 14, "weight": "bold", "color": "#24364B"},
    "xlabel_kw": {"size": 9, "color": "#415268"},
    "ylabel_kw": {"size": 9, "color": "#415268"},
    "xtick_kw": {"colors": "#415268", "labelsize": 8, "length": 0},
    "ytick_kw": {"colors": "#415268", "labelsize": 8, "length": 0},
    "spines_kw": {"color": "#CED8DB"},
    "plot_kw": {"lw": 0.9, "alpha": 0.55, "solid_capstyle": "round"},
    "highlight_kw": {"lw": 2.2, "marker": "o", "markevery": 3, "markersize": 4},
    "scatter_kw": {"s": 18, "marker": "D", "zorder": 4},
    "grid_kw": {"lw": 0.6, "color": "#DDE6E5"},
    "stat_text_kw": {"size": 9, "weight": "bold"},
    "bar_kw": {"width": 0.62},
    "reference_kw": {"lw": 0.5, "alpha": 0.35},
    "guide_text_kw": {"size": 8},
    "cell_text_kw": {"size": 6},
    "barh_kw": {"height": 0.72},
    "annotation_kw": {"size": 9},
    "inside_annotation_kw": {"color": "white"},
    "summary_kw": {"size": 9, "color": "#415268"},
}


def cases(returns: pd.Series) -> dict[str, tuple[tuple, dict[str, Any]]]:
    real, estimates = withdrawal_rates(returns, 0)
    return {
        "cagr_trend": ((returns,), {"nyears": 10}),
        "size_growth": ((returns,), {"nyears": 10}),
        "value_growth": ((returns,), {"nyears": 10}),
        "dispersion": ((returns,), {}),
        "drawdowns_lines": ((returns, None), {"ylabel": "Loss from initial value"}),
        "drawdowns_bars": ((None, returns), {}),
        "invest_target_lines": ((returns,), {"target": 90000}),
        "invest_target_bars": ((returns,), {"target": 90000}),
        "rolling_returns": ((returns,), {"periods": 3}),
        "distribution_of_returns": ((returns,), {}),
        "withdrawal_rates_lines": ((estimates,), {"years": 22, "wr_real": real}),
        "withdrawal_rates_bars": ((estimates.loc[22], real.loc[22]), {}),
        "cagr_map": ((returns,), {"nyears": len(returns)}),
    }


def measurements(fig: Figure, name: str) -> list:
    """Compare data coordinates, excluding decorative fills and bar thickness."""
    values: list[Any] = []
    for ax in fig.axes:
        values.extend([ax.get_xlim(), ax.get_ylim()])
        values.extend(line.get_xydata() for line in ax.lines)
        values.extend(
            group.datavalues
            for group in ax.containers
            if isinstance(group, BarContainer)
        )
        for item in ax.collections:
            if isinstance(item, PathCollection):
                values.append(item.get_offsets())
            if name == "cagr_map" and isinstance(item.norm, BoundaryNorm):
                values.extend([item.get_array(), item.norm.boundaries])
        values.append([t.get_text() for t in ax.texts])
    return values


def check_bounds(fig: Figure, name: str) -> list[str]:
    """Flag clipping, crowded ticks, oversized cell labels and panel overlaps."""
    issues = []
    for ax in fig.axes:
        ticks = []
        for axis, labels in enumerate((ax.get_xticklabels(), ax.get_yticklabels())):
            visible = []
            for tick in labels:
                box = tick.get_window_extent()
                low, high = ax.bbox.get_points()[:, axis]
                if low - 1 <= box.get_points()[:, axis].mean() <= high + 1:
                    visible.append(tick)
            if any(
                a.get_window_extent().overlaps(b.get_window_extent())
                for a, b in pairwise(visible)
            ):
                issues.append("Adjacent tick labels overlap")
            ticks.extend(visible)
        for t in (ax.title, ax.xaxis.label, ax.yaxis.label, *ax.texts, *ticks):
            if not t.get_visible() or not t.get_text():
                continue
            box = t.get_window_extent()
            excess = max(-box.x0, -box.y0, box.x1 - fig.bbox.x1, box.y1 - fig.bbox.y1)
            if excess > 0.5:
                issues.append(f"{t.get_text()[:22]} ({excess:.1f}px outside)")
            if (
                t in ax.texts
                and ax.title.get_text()
                and ax.title.get_window_extent().overlaps(box)
            ):
                issues.append(f"title overlaps {t.get_text()}")
    if name == "cagr_map":
        ax = fig.axes[0]
        width, height = ax.transData.transform((1, 0)) - ax.transData.transform((0, 1))
        for label in ax.texts:
            box = label.get_window_extent()
            if label.get_text() and (box.width > width or box.height > height):
                issues.append("Cell labels exceed the available space")
                break
    if name == "drawdowns_bars":
        labels = fig.axes[0].get_xticklabels()
        if any(
            t.get_text() and t.get_window_extent().overlaps(fig.axes[1].bbox)
            for t in labels
        ):
            issues.append("Year labels enter the depth panel")
    return issues


def stress_cases(returns: pd.Series) -> None:
    """Check extrema with identical balances and a centered duration label."""
    for chart in (fc.drawdowns_lines, fc.size_growth, fc.value_growth):
        if chart is fc.drawdowns_lines:
            ax = chart(returns.iloc[:8] * 0 - 0.05, None)
            a = ax.title
            b = next(t for t in ax.get_xticklabels() if t.get_text() == "8")
        else:
            growth = fc.size_growth if chart is fc.size_growth else fc.value_growth
            ax = growth(returns * 0, nyears=10)[0]
            (a,) = ax.texts
            b = ax.title
        fig = plt.gcf()
        try:
            fig.savefig(OUTPUT / f"{chart.__name__}-stress.png", dpi=100)
            if a.get_window_extent().overlaps(b.get_window_extent()):
                print(
                    chart.__name__,
                    "stress: overlapping labels",
                    a.get_text(),
                    b.get_text(),
                )
        finally:
            plt.close(fig)


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, nargs="?", default=DEFAULT_CSV)
    parser.add_argument(
        "--update-docs",
        action="store_true",
        help="Refresh the 14 standard ArcticGates images in docs/images/charts.",
    )
    config = parser.parse_args()
    returns = load_returns(config.csv)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    stress_cases(returns)
    sections = []
    charts = cases(returns)
    lengths, depths, _ = length_depth_drawdowns(returns)
    estimates = charts["withdrawal_rates_lines"][0][0]
    peak_rate = estimates.loc[15:40].max().max()
    rate_ceiling = max(0.10, np.ceil(peak_rate * 20) / 20)
    for name, (args, options) in charts.items():
        variants = []
        for compact in (False, True):
            mode = "compact" if compact else "standard"
            baseline: list[Any] = []
            for theme, style in (
                ("ArcticGates", {}),
                ("Application", APPLICATION_STYLE),
                ("Matplotlib", {"use_default_style": False}),
            ):
                result = getattr(fc, name)(*args, **options, **style)
                fig = (result[0] if isinstance(result, tuple) else result).figure
                try:
                    if name == "drawdowns_lines":
                        ax = fig.axes[0]
                        if lengths.max() <= 3:
                            ax.set_xlim(0, 4)
                        if depths.min() > -0.10:
                            ax.set_ylim(-0.12, 0)
                            ax.set_yticks([0, -0.03, -0.06, -0.09, -0.12])
                    if name == "withdrawal_rates_lines" and rate_ceiling > 0.10:
                        ax, minima = result
                        ax.set_yticks(np.linspace(0, rate_ceiling, 11))
                        ax.set_ylim(0, rate_ceiling)
                        bands = [
                            c
                            for c in ax.collections
                            if isinstance(c, FillBetweenPolyCollection)
                        ]
                        if bands:
                            bands[-1].set_data(minima.index, minima, rate_ceiling)
                    if name == "cagr_map":
                        fig.axes[1].tick_params(axis="x", labelsize=7)
                        ax = result[0]
                        ax.set_aspect("equal")
                        durations = [1, *range(5, len(returns) + 1, 5)]
                        ax.set_xticks(
                            [year - 0.5 for year in durations], labels=durations
                        )
                    if name == "drawdowns_bars":
                        fig.set_size_inches(10, 6)
                        for panel in fig.axes:
                            panel.yaxis.labelpad = 52
                    if compact:
                        fig.set_size_inches(6.4, 4.2)
                        if name == "drawdowns_bars":
                            fig.axes[0].tick_params(axis="x", labelsize=6)
                        elif name == "cagr_map":
                            fig.axes[1].tick_params(axis="x", labelsize=5)
                        elif name == "invest_target_lines":
                            fig.axes[0].tick_params(axis="x", labelsize=8)
                    data = BytesIO()
                    fig.savefig(data, format="png", dpi=100)
                    issues = check_bounds(fig, name)
                    if issues:
                        print(name, mode, theme, issues[:4])
                    values = measurements(fig, name)
                    if baseline:
                        for a, b in zip(baseline, values, strict=True):
                            np.testing.assert_array_equal(a, b, err_msg=name)
                    else:
                        baseline = values
                    filename = f"{name}-{mode}-{theme}.png"
                    (OUTPUT / filename).write_bytes(data.getvalue())
                    encoded = b64encode(data.getvalue()).decode()
                    variants.append(
                        f'<figure class="{mode}"><figcaption>{theme} · {int(fig.bbox.width)} &times; {int(fig.bbox.height)}</figcaption><img alt="{name} {theme}" src="data:image/png;base64,{encoded}"><small>{escape(" · ".join(issues))}</small></figure>'
                    )
                finally:
                    plt.close(fig)
        sections.append(
            f'<section id="{name}"><h2>{name}</h2><div>{"".join(variants)}</div></section>'
        )
    menu = "".join(f"<option>{name}</option>" for name in charts)
    period = f"{returns.index[0]}-{returns.index[-1]}"
    html = (
        """<!doctype html><html lang="en"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>fincharts · Chart gallery</title>
    <style>
    body{background:#edf1f4;color:#173246;font:16px system-ui;margin:0 auto;width:95%;max-width:2100px}
    header{background:#edf1f4;position:sticky;top:0;z-index:1;padding:14px 0;border-bottom:1px solid #bacbd4}
    select,button{padding:7px;margin:4px;font:inherit}section{scroll-margin-top:90px}
    div{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(390px,100%),1fr));gap:16px}
    figure{background:white;margin:0;padding:10px}img{width:100%;cursor:zoom-in;display:block}
    figcaption{color:#00665b;font-weight:600}small{color:#a13551}
    .compact,body.small .standard{display:none}body.small .compact{display:block}
    dialog{border:0;max-width:94vw}dialog img{width:auto;max-width:100%;cursor:zoom-out}
    </style><h1>fincharts · Chart gallery</h1>
    <p>"""
        + f"""{len(charts)} charts · 3 styles · 2 sizes · Nominal annual returns, """
        + period
        + """ · Click a chart to enlarge. Red notes flag potential layout issues.</p>
    <header><select aria-label="Chart" onchange="location.hash=this.value"><option value="">All charts</option>"""
        + menu
        + """</select>
    <label><input type="checkbox" onchange="document.body.classList.toggle('small',this.checked)"> Compact · 640 &times; 420</label></header>
    <dialog onclick="this.close()"><img alt="Expanded chart"></dialog>"""
        + "".join(sections)
        + """
    <script>const dialog=document.querySelector('dialog');document.querySelectorAll('figure img').forEach(img=>img.onclick=()=>{dialog.firstChild.src=img.src;dialog.showModal()})</script></html>"""
    )
    (OUTPUT / "index.html").write_text(html, encoding="utf-8")
    if config.update_docs:
        images = ROOT / "docs/images/charts"
        images.mkdir(parents=True, exist_ok=True)
        # The dispersion guide also compares a longer investment horizon.
        ax, _ = fc.deviation_from_cagr(returns, nyears=15)
        try:
            ax.figure.savefig(images / "deviation_from_cagr.png", dpi=100)
        finally:
            plt.close(ax.figure)
        for name in charts:
            source = OUTPUT / f"{name}-standard-ArcticGates.png"
            (images / f"{name}.png").write_bytes(source.read_bytes())


if __name__ == "__main__":
    main()
