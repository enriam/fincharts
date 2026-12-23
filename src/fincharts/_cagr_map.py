from collections.abc import Sequence
from typing import Any, cast

import numpy as np
import pandas as pd
from matplotlib import colormaps, colors
from matplotlib.axes import Axes
from matplotlib.axis import Axis
from matplotlib.ticker import FixedLocator
from mpl_toolkits.axes_grid1.inset_locator import inset_axes  # type: ignore[import-untyped]

from . import calculations as cal
from ._axes import resolve_axes
from ._styling import apply_axes, resolve_style
from .colors import cagr_colormap
from .styles import cagr_map_style


def cagr_map(
    data: pd.Series, ax: Axes | None = None, *, show_data: bool = False, **kwargs: Any
) -> tuple[Axes, pd.DataFrame]:
    """Plot annualized returns by start year and investment duration.

    Parameters
    ----------
    data
        Annual simple returns in decimal units, indexed by consecutive dates
        or periods in ascending yearly order.
    ax
        Axes to draw on. With None, use the current axes or create a figure if
        none is open.
    show_data
        Display each available CAGR rounded to a whole percentage point.
    **kwargs
        Use nyears to limit the displayed durations. Set title, xlabel and
        ylabel for chart text. Use heatmap_kw for pcolor,
        cell_text_kw for values and colorbar_kw for the horizontal scale.
        A supplied cmap overrides the palette without changing the bins.

    Returns
    -------
    ax : matplotlib.axes.Axes
        Axes containing the chart.
    matrix : pandas.DataFrame
        Full CAGR matrix in percent, with start years in rows and durations in
        columns. Incomplete windows contain NaN.
    """
    # --- CHECK ARGUMENTS
    ax = resolve_axes(ax, layout="constrained")

    # --- ARGUMENTS
    title = kwargs.get("title", "CAGR Map")
    xlabel = kwargs.get("xlabel", "Years Invested")
    ylabel = kwargs.get("ylabel", "Start Year")
    nyears = kwargs.get("nyears", 20)
    palette, block = resolve_style(cagr_map_style, kwargs)
    heatmap_kw = block("heatmap_kw")
    if "cmap" in heatmap_kw or not palette:
        cmap = colormaps.get_cmap(heatmap_kw.pop("cmap", None))
    else:
        cmap = cagr_colormap(
            palette.get("negative", "C1"), palette.get("positive", "C0")
        )

    # Both the map and its key use the same fixed percentage-point intervals.
    bounds = np.array([-15, -10, -5, 0, 5, 10, 15])
    norm = colors.BoundaryNorm(bounds, ncolors=cmap.N, extend="both")
    pf_cagr = cal.cagr_matrix(data)
    heatmap = ax.pcolor(pf_cagr.to_numpy(), cmap=cmap, norm=norm, **heatmap_kw)

    # -- Insert colorbar within its own axis (guide to heatmap colors)
    axins = inset_axes(
        ax,
        width="55%",
        height="1.8%",
        loc="lower right",
        bbox_to_anchor=(-0.035, 0.12, 1, 1),
        bbox_transform=ax.transAxes,
        borderpad=0,
    )
    axins.set_in_layout(False)
    cbar = ax.figure.colorbar(
        heatmap,
        cax=axins,
        orientation="horizontal",
        extend="both",
        **block("colorbar_kw"),
    )
    cbar.ax.xaxis.set_label_position("top")
    cbar.set_label("CAGR", **block("colorbar_label_kw"))
    labels = [f"{value}%" for value in bounds]
    labels[0] = f"< {labels[0]}"
    labels[-1] += " <"
    cbar.set_ticks(bounds.tolist(), labels=labels)
    cbar.ax.tick_params(axis="x", **block("colorbar_tick_kw"))
    cbar.outline.set(**block("colorbar_outline_kw"))
    cbar.dividers.set(**block("colorbar_dividers_kw"))

    max_cols = min(nyears, pf_cagr.shape[1])
    ax.set_xlim(0, max_cols)
    ax.xaxis.set_label_position("top")
    ax.xaxis.tick_top()
    ax.set_xticks(
        np.arange(max_cols) + 0.5, labels=[str(i) for i in range(1, max_cols + 1)]
    )
    ax.invert_yaxis()
    ax.set_yticks(np.arange(len(pf_cagr)) + 0.5, labels=pf_cagr.index)
    ax.yaxis.set_major_locator(_YearLocator(ax.get_yticks().tolist()))
    ax.spines[:].set_visible(False)
    apply_axes(ax, block, title, xlabel, ylabel)

    if show_data:
        text_kw = block(
            "cell_text_kw",
            horizontalalignment="center",
            verticalalignment="center",
        )
        for i in range(len(pf_cagr.index)):
            for j in range(len(pf_cagr.columns[:nyears])):
                value = cast(float, pf_cagr.iloc[i, j])
                s = "" if np.isnan(value) else f"{round(value, 0):.0f}%"
                ax.text(j + 0.5, i + 0.5, s, **text_kw)
    return ax, pf_cagr


class _YearLocator(FixedLocator):
    """Fit every year label to its row when the figure is resized."""

    _font_size: float | None = None
    _last_size: float | None = None

    def tick_values(self, vmin: float, vmax: float) -> Sequence[float]:
        rows = super().tick_values(vmin, vmax)
        if not isinstance(self.axis, Axis) or len(rows) == 0:
            return rows
        ticks = self.axis.get_major_ticks(len(rows))
        current = float(ticks[0].label1.get_fontsize())
        if self._font_size is None or current != self._last_size:
            self._font_size = current
        ax = self.axis.axes
        row_height = ax.bbox.height * 72 / ax.figure.dpi / len(rows)
        size = min(self._font_size, max(1.0, row_height * 0.8))
        self._last_size = size
        for tick in ticks:
            tick.label1.set_fontsize(size)
        return rows
