"""Resolve independent Matplotlib keyword blocks without mutating callers."""

import warnings
from collections.abc import Callable
from functools import partial
from typing import Any

from matplotlib import cbook
from matplotlib.axes import Axes
from matplotlib.collections import Collection
from matplotlib.colors import to_rgba
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.text import Text

from .styles import default_style

_ARTISTS = {
    **dict.fromkeys(
        ("plot_kw", "estimated_plot_kw", "highlight_kw", "reference_kw", "grid_kw"),
        Line2D,
    ),
    **dict.fromkeys(
        (
            "bar_kw",
            "estimated_bar_kw",
            "observed_bar_kw",
            "barh_kw",
            "background_kw",
            "spines_kw",
            "colorbar_outline_kw",
        ),
        Patch,
    ),
    **dict.fromkeys(
        (
            "scatter_kw",
            "highlight_scatter_kw",
            "fill_kw",
            "heatmap_kw",
            "colorbar_dividers_kw",
        ),
        Collection,
    ),
    **dict.fromkeys(
        (
            "title_kw",
            "cell_text_kw",
            "colorbar_label_kw",
            "suptitle_kw",
            "xlabel_kw",
            "ylabel_kw",
            "stat_text_kw",
            "guide_text_kw",
            "annotation_kw",
            "inside_annotation_kw",
            "outside_annotation_kw",
            "summary_kw",
        ),
        Text,
    ),
}


# Native mode retains chart geometry and the distinction between estimated
# and observed paths. Values come from the individual chart template.
_NATIVE_PROPERTIES = {
    "xtick_kw": ("labelrotation", "pad"),
    "ylabel_kw": ("labelpad",),
    "estimated_plot_kw": ("linestyle",),
    "grid_kw": ("which",),
}

BlockResolver = Callable[..., dict[str, Any]]


def resolve_style(
    template: dict[str, dict[str, Any]],
    options: dict[str, Any],
    *,
    signed_bars: bool = False,
) -> tuple[dict[str, Any], BlockResolver]:
    """Bind the chart template once. Only validate blocks the chart uses."""
    block = partial(_resolve_block, template, options)
    for key in options:
        if key.endswith("_kw") and key not in default_style:
            warnings.warn(
                f"Unknown fincharts style block: {key!r}", UserWarning, stacklevel=3
            )

    palette = block("palette")
    if signed_bars:
        palette.setdefault("positive", "C0")
        palette.setdefault("negative", "C1")
    for role, color in palette.items():
        if isinstance(color, str) and color.startswith("C") and color[1:].isdigit():
            palette[role] = to_rgba(color)
    return palette, block


def growth_line_style(
    block: BlockResolver, key: str, palette: dict[str, Any], role: str
) -> dict[str, Any]:
    """Soften negative growth paths while respecting explicit line overrides."""
    color = palette.get(role)
    if role == "negative" and color is not None:
        return block(key, color=color, alpha=0.5)
    return block(key, color=color)


def uses_block(options: dict[str, Any], key: str) -> bool:
    """Keep optional layers off in native mode unless explicitly requested."""
    return options.get("use_default_style", True) or key in options


def _resolve_block(
    template: dict[str, dict[str, Any]],
    options: dict[str, Any],
    key: str,
    *,
    box_color: Any = None,
    **fallback: Any,
) -> dict[str, Any]:
    """Normalize caller aliases before merging into canonical defaults."""
    styled = options.get("use_default_style", True)
    defaults = template[key]
    if not styled:
        defaults = {
            k: defaults[k] for k in _NATIVE_PROPERTIES.get(key, ()) if k in defaults
        }
    supplied = options.get(key, {})
    # Original template blocks select defaults. A new dictionary is an
    # explicit override even when its values equal the common properties.
    if styled and (supplied is default_style.get(key) or supplied is defaults):
        supplied = {}
    if (
        box_color is not None
        and defaults.get("bbox") is not None
        and "bbox" not in supplied
    ):
        # Only the solid statistic labels use the highlight as their fill.
        box = {**defaults["bbox"], "edgecolor": box_color}
        if key == "stat_text_kw":
            box["facecolor"] = box_color
        fallback["bbox"] = box
    if key in _ARTISTS:
        supplied = cbook.normalize_kwargs(supplied, _ARTISTS[key])
    if key == "background_kw" and "alpha" in supplied and "facecolor" not in supplied:
        # Keep the existing axes color for opacity-only overrides.
        defaults = {}
    if "c" in supplied or "facecolor" in supplied:
        fallback.pop("color", None)
    merged = {**defaults, **fallback}
    if key in ("xtick_kw", "ytick_kw", "colorbar_tick_kw"):
        if "colors" in supplied:
            merged.pop("labelcolor", None)
        if "rotation" in supplied:
            merged.pop("labelrotation", None)
    merged.update(supplied)
    return merged


def apply_axes(
    ax: Axes,
    block: BlockResolver,
    title: str | None,
    xlabel: str | None,
    ylabel: str,
) -> None:
    """Apply shared text, tick and panel properties."""
    if title is not None:
        ax.set_title(title, **block("title_kw"))
    if xlabel is not None:
        ax.set_xlabel(xlabel, **block("xlabel_kw"))
    ax.set_ylabel(ylabel, **block("ylabel_kw"))
    ax.tick_params(axis="x", **block("xtick_kw"))
    ax.tick_params(axis="y", **block("ytick_kw"))
    ax.spines[:].set(**block("spines_kw"))
    ax.patch.set(**block("background_kw"))


def apply_grid(ax: Axes, grid: dict[str, Any], *, minor_y: bool = False) -> None:
    """Use the same grid properties on cohort charts, including log subdivisions."""
    if not grid:
        return
    if grid.get("visible") is False:
        ax.grid(False, which=grid.get("which", "both"), axis=grid.get("axis", "both"))
        return
    ax.grid(**grid)
    if minor_y and "which" not in grid and grid.get("axis") != "x":
        ax.grid(**(grid | {"axis": "y", "which": "minor"}))


def bar_summary_kwargs(
    block: BlockResolver, color: Any, *, verticalalignment: str
) -> dict[str, Any]:
    """Align the summary and match its border to the guide color."""
    return block(
        "summary_kw",
        color=color,
        box_color=color,
        horizontalalignment="center",
        verticalalignment=verticalalignment,
    )
