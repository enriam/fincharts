from typing import Any, cast

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.ticker import MultipleLocator

from ._styling import apply_axes, resolve_style
from .styles import withdrawal_rates_bars_style


def withdrawal_rates_bars(
    wr_estim: pd.Series, wr_real: pd.Series, ax: Axes | None = None, **kwargs: Any
) -> Axes:
    """Compare projected and observed withdrawal rates by start year.

    Parameters
    ----------
    wr_estim
        Estimated annual withdrawal fractions indexed by start year for one
        retirement duration.
    wr_real
        Observed fractions for the same start years and duration. Missing
        values indicate incomplete histories.
    ax
        Axes to draw on. Pass None to create a new figure.
    **kwargs
        Set title, xlabel and ylabel for labels. Use xmin and xmax
        to limit the start years shown. Use bar_kw for both series,
        estimated_bar_kw and observed_bar_kw for individual layers, and
        legend_kw for the legend.

    Returns
    -------
    ax : matplotlib.axes.Axes
        Axes containing the chart.
    """
    # --- CHECK AXES
    if ax is None:
        _fig, ax = plt.subplots(figsize=(10, 6), layout="constrained")

    # --- ARGUMENTS
    xlabel = kwargs.get("xlabel", "Start Year")
    ylabel = kwargs.get("ylabel", "WR")
    palette, block = resolve_style(
        withdrawal_rates_bars_style, kwargs, signed_bars=True
    )
    title = kwargs.get("title", "Withdrawal Rates")

    # --- CALCULATIONS
    wr_estim = wr_estim.rename(index=int)
    wr_real = wr_real.rename(index=int)
    # Pandas preserves the Series and its index when dispatching this ufunc.
    wr_max = cast(pd.Series, np.fmax(wr_estim, wr_real))

    # extract kwargs
    xmin = kwargs.get("xmin", wr_estim.index[0] - 1)
    xmax = kwargs.get("xmax", wr_estim.index[-1] + 1)

    # --- CHART
    min_wr = min(wr_estim.min(), wr_real.min())
    positive, negative = palette["positive"], palette["negative"]
    normal = palette.get("positive_secondary", positive)
    highlight = palette.get("neutral", negative)
    low = palette.get("neutral", palette.get("negative_secondary", negative))
    estim_clrs = [normal if val > min_wr else low for val in wr_estim]
    real_clrs = [normal if val > min_wr else low for val in wr_real]
    scatter_clrs = [positive if val > wr_estim.min() else highlight for val in wr_max]
    estimated = block("bar_kw", color=estim_clrs, label="estimated")
    estimated.update(block("estimated_bar_kw"))
    estimated.setdefault(
        "hatch", withdrawal_rates_bars_style["estimated_bar_kw"]["hatch"]
    )
    observed = block("bar_kw", color=real_clrs, label="real")
    observed.update(block("observed_bar_kw"))
    est_bars = ax.bar(wr_estim.index, cast(Any, wr_estim.values), **estimated)
    real_bars = ax.bar(wr_real.index, cast(Any, wr_real.values), **observed)
    ax.scatter(
        wr_max.index,
        cast(Any, wr_max.values),
        **block("scatter_kw", color=scatter_clrs),
    )

    label = block("stat_text_kw", horizontalalignment="center", box_color=highlight)
    ax.text(
        cast(int, wr_estim.idxmin()),
        wr_estim.min() + 0.008,
        f"{round(wr_estim.min() * 100, 1)}%",
        **label,
    )

    reference = block("reference_kw", color=positive)
    guide = block(
        "guide_text_kw",
        color=positive,
        horizontalalignment="right",
        verticalalignment="center",
    )
    for val in (0.05, 0.10, 0.15):
        ax.axhline(val, **reference)
        ax.text(xmin - 1, val, f"{round(val * 100)}%", **guide)
    ax.axhline(0.0005, **reference)
    ax.set_xlim(left=xmin, right=xmax)
    ax.xaxis.set_major_locator(MultipleLocator(5 if xmax - xmin >= 6 else 1))
    ax.tick_params(axis="y", which="both", left=False, labelleft=False)
    ax.spines[:].set_visible(False)
    apply_axes(
        ax,
        block,
        title,
        xlabel,
        ylabel,
    )

    legend = block("legend_kw", handles=[real_bars, est_bars], labels=["Real", "Estim"])
    ax.legend(**legend)
    return ax
