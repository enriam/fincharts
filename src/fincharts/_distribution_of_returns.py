from itertools import pairwise
from math import ceil
from typing import Any

import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.colors import to_rgba
from matplotlib.ticker import PercentFormatter

from ._axes import resolve_axes
from ._styling import apply_axes, resolve_style
from ._validation import finite_values, validate_annual_index
from .styles import distribution_of_returns_style


def distribution_of_returns(
    data: pd.Series,
    ax: Axes | None = None,
    *,
    compare_with: pd.Series | None = None,
    **kwargs: Any,
) -> Axes:
    """Plot the share of annual observations in each return range.

    Parameters
    ----------
    data
        Annual simple returns in decimal units, indexed by consecutive years
        or integer positions.
    ax
        Axes to draw on. With None, use the current axes or create a figure if
        none is open.
    compare_with
        Annual decimal returns for the other panel. Pass each series to the
        opposite panel to share the frequency scale while counting each sample
        separately.
    **kwargs
        Set title and legend_title for the chart and return range axis.
        Use barh_kw for horizontal bars and annotation_kw for shares.

        Pass Matplotlib keyword blocks as described in fincharts.styles.
        Set use_default_style=False to omit ArcticGates defaults.

    Returns
    -------
    ax : matplotlib.axes.Axes
        Axes containing the chart.
    """
    validate_annual_index(data.index, positional=True)
    returns = finite_values(data)
    ax = resolve_axes(ax, layout="constrained")

    # Integer percentage boundaries keep exact decimal thresholds in their bin.
    thresholds = range(-50, 51, 10)
    edges = np.array([-np.inf, *thresholds, np.inf]) / 100
    counts, _ = np.histogram(returns, bins=edges)
    labels = [
        "< -50%",
        *(f"[{lo}%, {hi}%)" for lo, hi in pairwise(thresholds)),
        ">= 50%",
    ]
    shares = counts / returns.size
    peak = shares.max()
    if compare_with is not None:
        validate_annual_index(compare_with.index, positional=True)
        other = finite_values(compare_with)
        other_counts, _ = np.histogram(other, bins=edges)
        peak = max(peak, other_counts.max() / other.size)
    tenths = ceil(10 * peak)
    xmax = tenths / 10

    palette, block = resolve_style(
        distribution_of_returns_style, kwargs, signed_bars=True
    )
    colors = [
        palette["negative"] if edge < 0 else palette["positive"] for edge in edges[:-1]
    ]
    first_nonnegative = thresholds.index(0) + 1
    rows = np.arange(len(shares))
    rows[first_nonnegative:] += 1
    bar_kw = block("barh_kw", color=colors)
    bars = ax.barh(rows, shares, **bar_kw)
    ax.set_yticks(rows, labels=labels)
    # Reserve the top row for the summary, below any caller-supplied title.
    ax.set_ylim(rows[-1] + 0.6, -2)
    for bar, share in zip(bars, shares, strict=True):
        if share == 0:
            continue
        inside = share > 0.85 * xmax
        contrast = block(
            "inside_annotation_kw" if inside else "outside_annotation_kw",
            horizontalalignment="right" if inside else "left",
            verticalalignment="center",
        )
        ax.annotate(
            f"{share:.1%}",
            xy=(share, bar.get_y() + bar.get_height() / 2),
            xytext=(-4 if inside else 4, 0),
            textcoords="offset points",
            **block("annotation_kw", **contrast),
        )
    ax.set_xlim(0, xmax)
    ax.set_xticks(np.arange(tenths + 1) / 10)
    ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.spines["bottom"].set_position(("data", first_nonnegative))
    ax.set_axisbelow(False)
    ax.spines[["top", "right", "bottom"]].set_visible(False)
    apply_axes(
        ax,
        block,
        kwargs.get("title", "Distribution of Annual Returns"),
        "Share of annual returns",
        kwargs.get("legend_title", "Return Range"),
    )
    background = (
        ax.figure.get_facecolor()
        if to_rgba(ax.get_facecolor())[3] == 0
        else ax.get_facecolor()
    )
    for label in ax.get_xticklabels():
        label.set_verticalalignment("center")
        label.set_bbox({"facecolor": background, "edgecolor": "none", "pad": 1})
    ax.xaxis.set_label_coords(0.5, -0.02)
    negative = np.mean(returns < 0)
    ax.text(
        0.5,
        0.99,
        f"{returns.size} annual returns  ·  {1 - negative:.0%} nonnegative  ·  {negative:.0%} negative",
        transform=ax.transAxes,
        **block("summary_kw", horizontalalignment="center", verticalalignment="top"),
    )

    return ax
