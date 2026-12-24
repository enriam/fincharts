from itertools import pairwise
from typing import Any, cast

import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.ticker import PercentFormatter

from . import calculations as cal
from ._axes import resolve_axes
from ._styling import apply_axes, apply_grid, resolve_style, uses_block
from .styles import drawdowns_lines_style


def _loss_envelope(paths: pd.DataFrame) -> tuple[list[float], list[float]]:
    """Trace the lowest drawn segment, including crossings between year-ends."""
    x: list[float] = []
    y: list[float] = []
    values = paths.to_numpy()
    for year, (start, end) in enumerate(pairwise(values)):
        # A cohort ending here cannot extend into the next interval.
        active = np.isfinite(end)
        left, right = start[active], end[active]
        tied = np.flatnonzero(left == left.min())
        current = int(tied[right[tied].argmin()])
        if not x or left[current] != y[-1]:
            x.append(year)
            y.append(left[current])

        # Only paths ending lower can overtake the current minimum.
        while (below := np.flatnonzero(right < right[current])).size:
            gap = left[below] - left[current]
            fractions = gap / (gap + (right[current] - right[below]))
            first = int(fractions.argmin())
            t = fractions[first]
            x.append(year + t)
            y.append(left[current] + t * (right[current] - left[current]))
            current = int(below[first])
        x.append(year + 1)
        y.append(right[current])
    return x, y


def drawdowns_lines(data: pd.Series, ax: Axes | None, **kwargs: Any) -> Axes:
    """Overlay cohort drawdowns from the onset of each loss.

    Parameters
    ----------
    data
        Annual simple returns in decimal units, indexed by consecutive dates
        or periods in ascending yearly order.
    ax
        Axes to draw on. With None, use the current axes or create a figure if
        none is open.
    **kwargs
        Set title, xlabel and ylabel to customize the chart text. Use
        plot_kw for paths, fill_kw for shading between zero and the lowest
        path, reference_kw for extrema and stat_text_kw for their labels.
        Shading interpolates zero crossings between annual observations.

    Returns
    -------
    ax : matplotlib.axes.Axes
        Axes containing the chart.
    """
    ax = resolve_axes(ax, layout="constrained")

    # kwargs
    title = kwargs.get("title", "Drawdowns")
    xlabel = kwargs.get("xlabel", "Years Invested")
    ylabel = kwargs.get("ylabel", "CAGR")
    palette, block = resolve_style(drawdowns_lines_style, kwargs)

    # --- CALCULATIONS
    # -- Drawdowns
    lengths, depths, pf_drawdowns = cal.length_depth_drawdowns(data)
    zeros_row = pd.DataFrame(
        np.zeros((1, len(pf_drawdowns.columns))),
        index=[0],
        columns=pf_drawdowns.columns,
    )
    pf_drawdowns = pd.concat([zeros_row, pf_drawdowns]).reset_index(drop=True)

    # --- CHART
    loss = palette.get("negative")
    ax.plot(pf_drawdowns, **block("plot_kw", color=palette.get("positive")))
    if uses_block(kwargs, "fill_kw") and not pf_drawdowns.empty:
        years_fill, losses = _loss_envelope(pf_drawdowns)
        fill = block("fill_kw", color=loss)
        fill.setdefault("where", np.asarray(losses) <= 0)
        fill.setdefault("interpolate", True)
        ax.fill_between(years_fill, losses, **fill)

    max_length = lengths.max()
    max_depth = depths.min()
    reference = block("reference_kw", color=loss)
    ax.axvline(max_length, **reference)
    ax.axhline(max_depth, **reference)

    x = pf_drawdowns.min(axis=1).idxmin() if len(pf_drawdowns.columns) else 0
    label = block("stat_text_kw", horizontalalignment="center", box_color=loss)
    ax.text(
        cast(int, x),
        max_depth - 0.02,
        f"{round(max_depth * 100, 1)}%",
        **{"verticalalignment": "top", **label},
    )

    # x axis
    min_labels = 15
    max_labels = 30
    xmax = max(max_length + 3, min_labels)
    ax.set_xlim(0, xmax)
    step = 2 if len(ax.get_xticklabels()) > max_labels else 1
    years = sorted(set(range(0, int(xmax) + 1, step)) | {int(max_length)})
    ax.set_xticks(years)
    ax.xaxis.tick_top()
    ax.set_ylim(-1.0, 0.0)
    ax.set_yticks(np.linspace(-1.0, 0.0, 11))
    ax.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    apply_axes(
        ax,
        block,
        title,
        xlabel,
        ylabel,
    )
    # Highlight the year itself so the duration shares its tick and baseline.
    duration = ax.xaxis.get_major_ticks()[years.index(int(max_length))].label2
    duration.set(**label)
    apply_grid(ax, block("grid_kw"))
    return ax
