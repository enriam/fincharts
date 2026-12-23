from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.colors import to_rgba
from matplotlib.ticker import AutoMinorLocator, PercentFormatter

from ._styling import apply_axes, apply_grid, resolve_style, uses_block
from .styles import withdrawal_rates_lines_style


def withdrawal_rates_lines(
    wr_estim: pd.DataFrame,
    ax: Axes | None = None,
    years: int = 30,
    wr_real: pd.DataFrame | None = None,
    **kwargs: Any,
) -> tuple[Axes, pd.Series]:
    """Plot cohort withdrawal rates by retirement duration.

    Parameters
    ----------
    wr_estim
        Estimated annual withdrawal fractions with durations in rows and start
        years in columns.
    ax
        Axes to draw on. Pass None to create a new figure.
    years
        Retirement duration in years to highlight when visible.
    wr_real
        Observed fractions aligned with wr_estim. Pass None to show only the
        minimum rate at each duration.
    **kwargs
        Use xmin and xmax for the first and last durations shown (15 and 40
        by default).
        Use wr_label for the highlighted rate and annotation_kw for its
        appearance. Set title, xlabel and ylabel for chart text. Use plot_kw for both
        series, estimated_plot_kw for estimates and highlight_kw for the
        minimum-only path.

    Returns
    -------
    ax : matplotlib.axes.Axes
        Axes containing the chart.
    swr_mins : pandas.Series
        Minimum estimated withdrawal fraction across cohorts at each duration.

    Raises
    ------
    ValueError
        The limits are invalid or estimates do not cover the visible years.
    """
    years_min = kwargs.get("xmin", 15)
    years_max = kwargs.get("xmax", 40)
    if not (
        pd.api.types.is_integer(years_min)
        and pd.api.types.is_integer(years_max)
        and 1 <= years_min < years_max
    ):
        raise ValueError(
            "xmin and xmax must be integer durations with 1 <= xmin < xmax"
        )

    years_min, years_max = int(years_min), int(years_max)
    visible = wr_estim.loc[years_min:years_max]
    if (
        visible.empty
        or not visible.index.equals(pd.RangeIndex(years_min, years_max + 1))
        or not np.isfinite(visible.to_numpy(dtype=float, na_value=np.nan)).all()
    ):
        raise ValueError(
            f"Expected complete withdrawal estimates for years {years_min} to {years_max}. "
            f"Recalculate with withdrawal_rates(..., max_years={years_max})."
        )

    if ax is None:
        _fig, ax = plt.subplots(figsize=(10, 6))

    title = kwargs.get("title", "Safe Withdrawal Rates")
    wr_label = kwargs.get("wr_label", "WR")
    xlabel = kwargs.get("xlabel", "Retirement Length")
    ylabel = kwargs.get("ylabel", "Withdrawal Rate")
    palette, block = resolve_style(withdrawal_rates_lines_style, kwargs)
    highlight = palette.get("neutral", to_rgba("C2"))
    swr_mins = wr_estim.min(axis=1)
    wr_min, wr_max = 0.0, 0.10

    if wr_real is not None:
        observed = block("plot_kw", color=palette.get("positive", to_rgba("C0")))
        estimated = observed | block("estimated_plot_kw")
        ax.plot(wr_estim.index, wr_estim, **estimated)
        ax.plot(wr_real.index, wr_real, **observed)
    else:
        minimum = block("highlight_kw", color=highlight)
        ax.plot(swr_mins.index, swr_mins, **minimum)

    ax.scatter(
        swr_mins.index,
        swr_mins,
        **block("scatter_kw", color=palette.get("positive_secondary")),
    )
    if years_min <= years <= years_max and years in swr_mins.index:
        swr_est = swr_mins.loc[years]
        reference = block("reference_kw")
        reference.setdefault("color", highlight)
        ax.axvline(years, **reference)
        if wr_min <= swr_est <= wr_max:
            marker = block("highlight_scatter_kw", color=highlight)
            ax.scatter(years, swr_est + 0.0003, **marker)
            label = block(
                "annotation_kw", verticalalignment="center", box_color=highlight
            )
            ha = label.setdefault(
                "horizontalalignment",
                "left" if years < (years_min + years_max) / 2 else "right",
            )
            ax.annotate(
                f"{wr_label} {round(swr_est * 100, 1)}%",
                xy=(years, swr_est),
                xytext=({"left": 7, "right": -7}.get(ha, 0), 7),
                textcoords="offset points",
                **label,
            )

    ax.set_xlim(years_min, years_max)
    ax.xaxis.set_minor_locator(AutoMinorLocator(5))
    ax.set_ylim(wr_min, wr_max)
    ax.set_yticks(np.arange(wr_min, wr_max + 0.01, 0.01))
    ax.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    ax.yaxis.set_minor_locator(AutoMinorLocator(2))
    ax.tick_params(labelright=True)
    apply_axes(ax, block, title, xlabel, ylabel)
    if uses_block(kwargs, "grid_kw"):
        apply_grid(ax, block("grid_kw"))
    if uses_block(kwargs, "fill_kw"):
        for bound, role in ((wr_min, "neutral"), (wr_max, "negative")):
            ax.fill_between(
                wr_estim.index,
                swr_mins,
                bound,
                **block("fill_kw", color=palette.get(role)),
            )
    return ax, swr_mins
