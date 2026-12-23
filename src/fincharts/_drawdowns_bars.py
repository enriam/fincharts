from collections.abc import Sequence
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.figure import Figure, SubFigure
from matplotlib.layout_engine import ConstrainedLayoutEngine
from numpy.typing import NDArray

from . import calculations as cal
from ._styling import apply_axes, bar_summary_kwargs, resolve_style
from ._validation import validate_annual_index
from .styles import drawdowns_bars_style


def drawdowns_bars(
    axs: Sequence[Axes] | NDArray[np.object_] | None,
    data: pd.Series,
    *,
    drawdowns: Sequence[pd.Series] | None = None,
    **kwargs: Any,
) -> tuple[Axes, Axes, dict[str, float | np.floating | np.integer]]:
    """Compare drawdown duration and depth by investment start year.

    Parameters
    ----------
    axs
        Axes for duration and depth, in that order. Pass None to create both.
    data
        Annual simple returns in decimal units, indexed by consecutive dates
        or periods in ascending yearly order.
    drawdowns
        Optional pair of durations and decimal depths indexed by start year,
        as returned by length_depth_drawdowns.
    **kwargs
        Set title, y1_label and y2_label for labels.
        Use ytop and ybottom to adjust the duration and depth scales.
        Pass suptitle_kw for the shared heading, bar_kw and scatter_kw
        for both panels, and summary_kw for the Ulcer Index.

    Returns
    -------
    ax1 : matplotlib.axes.Axes
        Axes showing loss duration in years.
    ax2 : matplotlib.axes.Axes
        Axes showing cumulative losses relative to initial capital.
    statistics : dict
        Deepest decimal loss, longest duration in years and Ulcer Index in
        percentage points.
    """
    # --- CHECK AXES
    fig: Figure | SubFigure
    standalone = axs is None
    styled = kwargs.get("use_default_style", True)
    if axs is None:
        fig, axs = plt.subplots(
            ncols=1,
            nrows=2,
            figsize=(10, 7.3),
            layout=ConstrainedLayoutEngine(h_pad=6 / 72) if styled else "constrained",
        )
    else:
        fig = axs[0].figure

    # --- ARGUMENTS
    title = kwargs.get("title", "Drawdown Duration and Depth")
    y1_label = kwargs.get("y1_label", "Length")
    y2_label = kwargs.get("y2_label", "Depth")
    palette, block = resolve_style(drawdowns_bars_style, kwargs, signed_bars=True)

    # --- DEFINITIONS
    ax1, ax2 = axs[0], axs[1]

    # --- CALCULATIONS
    # Drawdowns
    if drawdowns is None:
        lengths, depths, _ = cal.length_depth_drawdowns(data)
    else:
        validate_annual_index(data.index)
        lengths, depths = drawdowns

    # Ulcer Index
    ui = round(cal.ulcer_index(data, datatype="returns"), 1)

    # --- CHARTS
    heading = block("suptitle_kw")
    if styled and fig.get_layout_engine() is None:
        # Use the available top margin without repositioning caller-owned axes.
        heading.setdefault("y", 0.995)
    fig.suptitle(title, **heading)
    bar_kw = block("bar_kw", color=palette["negative"])
    scatter_kw = block("scatter_kw", color=palette["negative"])
    for ax, values, markers, ylabel in (
        (ax1, lengths, lengths[lengths > 0], y1_label),
        (ax2, depths, depths[depths < 0], y2_label),
    ):
        ax.bar(values.index, values, **bar_kw)
        ax.scatter(markers.index, markers, **scatter_kw)
        ax.set_xlim(lengths.index[0] - 1, lengths.index[-1] + 1)
        ax.tick_params(axis="y", which="both", left=False, labelleft=False)
        ax.spines[:].set_visible(False)
        apply_axes(
            ax,
            block,
            None,
            None,
            ylabel,
        )

    labels = [str(year) if lengths[year] > 0 else "" for year in lengths.index]
    ax1.set_xticks(lengths.index, labels)
    ax2.tick_params("x", which="both", top=False, bottom=False, labelbottom=False)

    # Duration guides are in years, depth guides in decimal returns.
    ytop = max(10, kwargs.get("ytop", ax1.get_ylim()[1]))
    step = 2 if ytop <= 15 else 5
    ybottom = cal.round_to_multiple(kwargs.get("ybottom", ax2.get_ylim()[0]), 0.1, 1)
    ybottom = min(ybottom, -0.5)
    positive = palette["positive"]
    reference = block("reference_kw", color=positive)
    guide = block(
        "guide_text_kw",
        color=positive,
        horizontalalignment="right",
        verticalalignment="center",
    )
    for val in np.arange(0, ytop + step, step=step):
        ax1.axhline(val, **reference)
        ax1.text(lengths.index[0] - 2, val, str(round(val)), **guide)
    ax1.axhline(0.1, **reference)
    for val in np.arange(0.0, ybottom - 0.1, -0.1):
        ax2.axhline(val, **reference)
        ax2.text(depths.index[0] - 2, val, f"{round(val * 100)}%", **guide)

    summary = bar_summary_kwargs(
        block, positive, verticalalignment="bottom" if standalone else "center"
    )
    s = f"Ulcer Index {ui}\nMax = [{round(100 * depths.min(), 1)}%, {lengths.max()}]"
    ax1.text(0.87, 1.05 if standalone else 1, s, transform=ax1.transAxes, **summary)

    # create dictionary with statistics and return
    d = {"deepest": depths.min(), "longest": lengths.max(), "ulcer index": ui}
    return ax1, ax2, d
