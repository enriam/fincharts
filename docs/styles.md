# Styling fincharts with Matplotlib

Run the examples in order from the repository root using the
[sample returns](../scripts/yearly_returns.csv). Each chart accepts keyword blocks named for
what they draw. A block contains the Matplotlib properties for that artist.
Pass data and financial options such as `nyears` separately.

## Choose a starting point

| Goal | What to pass |
| --- | --- |
| Use ArcticGates | Omit styling arguments or pass `**default_style` |
| Use [PortfolioCharts](#portfoliocharts) | Pass `**portfolio_charts_style("rolling_returns")` with the matching chart name |
| Use [Aubergine](#aubergine) | Pass `**aubergine_style("rolling_returns")` with the matching chart name |
| Inspect or reuse one chart's defaults | Import `<function_name>_style` from `fincharts.styles` |
| Adapt a few properties | Pass only the affected blocks |
| Use a Matplotlib context or your own palette | Set `use_default_style=False` and supply the blocks you need |

```python
import matplotlib.pyplot as plt
import pandas as pd
import fincharts as fc
from fincharts.styles import default_style, drawdowns_lines_style

data = pd.read_csv("scripts/yearly_returns.csv", index_col="Year")["Nominal"]
data.index = pd.PeriodIndex(data.index.astype(str), freq="Y")
fig, ax = plt.subplots(figsize=(9, 5), layout="constrained")
fc.drawdowns_lines(data, ax=ax, title="Drawdowns", **drawdowns_lines_style)
```

All 13 templates follow this naming convention. For example, the drawdown
template reserves extra space above the years with `title_kw["pad"]`.
To adjust only this space, pass `title_kw={"pad": 32}` directly. Pass
`title=` in the same call because a later `ax.set_title()` can reset padding.

## PortfolioCharts

ArcticGates remains the default. To opt in for a single plot, import
`portfolio_charts_style` and pass the exact chart function name. The factory
supports all 13 charts and raises `ValueError` for unknown names.

```python
from fincharts.styles import portfolio_charts_style

fig, ax = plt.subplots(figsize=(10, 6), layout="constrained")
style = portfolio_charts_style("rolling_returns")
fc.rolling_returns(data, ax=ax, periods=3, **style)
```

![Three-year rolling returns in PortfolioCharts](images/charts/rolling_returns_portfolio_charts.png)

Each call returns fresh keyword blocks including `use_default_style=False`.
For example, set `style["bar_kw"]["width"] = 0.6` before plotting to narrow
the bars. Other charts and global Matplotlib settings stay unchanged.

PortfolioCharts uses dark gray labels, light gray guides and tick labels
without tick marks. Drawdown paths are red and unshaded. Only `withdrawal_rates_lines`
shades the area below the minimum trajectory, using the neutral green.
The design draws on [Portfolio Charts](https://portfoliocharts.com/charts/rolling-returns/).

## Aubergine

Aubergine pairs left-aligned serif titles with ivory plotting areas,
horizontal dashed guides and narrow bars. Plum marks gains, copper
marks losses and teal highlights targets and withdrawal thresholds.

```python
from fincharts.styles import aubergine_style

fig, ax = plt.subplots(figsize=(10, 6), layout="constrained")
style = aubergine_style("rolling_returns")
fc.rolling_returns(data, ax=ax, periods=3, **style)
```

![Three-year rolling returns in Aubergine](images/charts/rolling_returns_aubergine.png)

Use the exact function name for any of the 13 charts. Each call returns
independent keyword blocks. For example, set `style["title_kw"]["loc"] = "center"`
before plotting to center the title. For the two-panel `drawdowns_bars`,
use `suptitle_kw` for the shared heading. The CAGR map uses its own
eight-color scale in `heatmap_kw["cmap"]`.

## Share an application style

Keep the common properties in one dictionary. To vary a single panel,
combine the outer dictionaries and merge the block you want to extend.
The following example keeps the application title color and size while
changing the drawdown title padding. It also passes `solid_capstyle` and
`markevery` straight to Matplotlib.

```python
shared = {
    "title_kw": {"size": 12, "color": "#24364B", "loc": "left"},
    "plot_kw": {"lw": 0.85, "alpha": 0.65, "solid_capstyle": "round"},
    "palette": {"positive": "#00665B", "negative": "#A13551"},
}
trend = shared | {"highlight_kw": {"marker": "o", "markevery": 3}}
losses = shared | {"title_kw": shared["title_kw"] | {"pad": 32}}

fig, (top, bottom) = plt.subplots(2, figsize=(9, 8), layout="constrained")
fc.cagr_trend(data, ax=top, nyears=10, **trend)
fc.drawdowns_lines(data, ax=bottom, **losses)
fig.savefig("cohorts.png", dpi=120)
```

For two drawdown bar panels, use `fc.drawdowns_bars(axes, data, **shared)`
with `axes = fig.subplots(2)` on a fresh figure. Set the shared heading
with `suptitle_kw`. The caller owns the layout of supplied figures.

## How overrides work

1. Each chart starts from its [template](../src/fincharts/styles/charts.py),
   built from the [common properties](../src/fincharts/styles/arctic_gates.py).
   `default_style` and `arctic_gates_style` name the same common template.
2. The chart chooses data-dependent properties, such as a loss color or
   the alignment of a percentage inside a bar.
3. Application properties override individual entries in each block.
   A nested `bbox` replaces the entire box. Use `bbox=None` to remove it.

Treat exported dictionaries as read-only. Passing the original blocks via
`**default_style` preserves chart exceptions, including the 0.3 width
of withdrawal bars. Passing `bar_kw=default_style["bar_kw"].copy()`
explicitly requests the common width of 0.5. A deep copy of a complete
template also supplies explicit box colors. Use partial overrides to let
callout boxes follow a new palette. Editing the common dictionary at
runtime does not rebuild chart templates.

The palette roles are `positive`, `positive_secondary`, `negative`,
`negative_secondary`, `neutral` and `neutral_secondary`. For example,
`neutral` colors the minimum withdrawal and the investment target. For
annual returns (`periods=1`), use `reference_kw` and `guide_text_kw` to
change the neutral guides independently of the signed bars.

## Inventory

The public name is the function name followed by `_style`. The middle
column lists the additions to the common template. The last column records
decisions still made by the existing plotting code, including conditional
styles and geometry to consider during migration.

| Chart | Template additions | Chart behavior to preserve |
| --- | --- | --- |
| `cagr_trend` | Common blocks | Cohort extremes, marker colors and shading |
| `size_growth` | Common blocks | Log scale, initial capital guide, tied and nearby endpoints |
| `value_growth` | Common blocks | Linear scale, thousands formatting and endpoint spacing |
| `dispersion` | Common blocks | Selected cohorts, minor log grid and tick visibility |
| `rolling_returns` | Vertical years and label padding | Sign colors, neutral annual guides and percentage text |
| `distribution_of_returns` | Zero x tick padding | Text contrast, central axis and background masks |
| `drawdowns_lines` | Title padding and loss callout | Highlight the duration tick and position the depth label |
| `drawdowns_bars` | Bar opacity, vertical years, label padding and summary | Figure heading spacing, panel guides and summary placement |
| `invest_target_lines` | Target opacity, width and layer order | First crossing and shaded target region |
| `invest_target_bars` | Vertical years, label padding and summary | Duration guides, no-hit case and statistics |
| `withdrawal_rates_lines` | Annotation and grid subdivisions | Observed and estimated paths, marker and annotation alignment |
| `withdrawal_rates_bars` | Width, vertical years, label padding and minimum callout | Observed overlay, estimate hatches and minimum selection |
| `cagr_map` | Common blocks | Fixed intervals, dynamic year labels and inset scale |

## Chart reference

| Chart | Blocks and Matplotlib destinations |
| --- | --- |
| Single-panel charts | `title_kw`, `xlabel_kw`, `ylabel_kw` → title and label setters |
| All charts | `xtick_kw`, `ytick_kw` → `tick_params`, `spines_kw` → spines, `background_kw` → axes patch |
| `cagr_trend`, `size_growth`, `value_growth` | `plot_kw` → cohort lines, `highlight_kw` → maximum and minimum paths, `stat_text_kw` → their labels, `fill_kw` → `fill_between`, `grid_kw` → `grid` |
| `cagr_trend`, `size_growth`, `value_growth`, `rolling_returns` | `scatter_kw` → endpoint markers |
| `size_growth` | `reference_kw` → initial capital baseline |
| `dispersion` | `plot_kw` → cohort lines, `highlight_kw` → constant CAGR path, `stat_text_kw` → statistics, `fill_kw` → bands, `grid_kw` → grid including minor y ticks unless `which` is set |
| `drawdowns_lines` | `plot_kw` → losses by cohort, `fill_kw` → [loss envelope with interpolated zero crossings](charts/drawdowns.md#by-years-since-the-first-loss), `grid_kw` → grid, `reference_kw` → extrema, `stat_text_kw` → labels |
| `drawdowns_bars` | `suptitle_kw` → shared figure title instead of `title_kw`, `bar_kw` and `scatter_kw` → both panels, `reference_kw` and `guide_text_kw` → guides, `summary_kw` → statistics |
| `invest_target_lines` | `plot_kw` → paths through the first hit, `scatter_kw` → endpoints, `reference_kw` → target, `fill_kw` → area above target, `stat_text_kw` → hit count, `grid_kw` → grid |
| `invest_target_bars` | `bar_kw` → years to target, `scatter_kw` → endpoints, `reference_kw` and `guide_text_kw` → guides, `summary_kw` → statistics |
| `withdrawal_rates_lines` | `plot_kw` → cohort paths, `estimated_plot_kw` → estimates, `highlight_kw` → minimum-only path, `reference_kw` → duration rule, `scatter_kw` → minima, `highlight_scatter_kw` → selected duration, `annotation_kw` → rate label, `grid_kw` → grid, `fill_kw` → bands |
| `withdrawal_rates_bars` | `bar_kw` → both layers, `estimated_bar_kw` and `observed_bar_kw` → layer overrides, `legend_kw` → legend, `stat_text_kw` → minimum, `scatter_kw` → markers, `reference_kw` and `guide_text_kw` → guides |
| `rolling_returns` | `bar_kw` → `bar`, `reference_kw` → horizontal rules, `guide_text_kw` → percentage labels |
| `cagr_map` | `heatmap_kw` → pcolor, `cell_text_kw` → optional percentages, `colorbar_kw` → horizontal scale |
| `distribution_of_returns` | `barh_kw` → `barh`, `annotation_kw` → share labels, `summary_kw` → summary text |

Use `palette` for sign-dependent colors and their secondary variants. Explicit
artist colors override the palette. For share labels, `annotation_kw` overrides
`inside_annotation_kw` and `outside_annotation_kw`. Set axis label colors in
`xlabel_kw` and `ylabel_kw`, and tick colors in `xtick_kw` and `ytick_kw`.
Use `summary_kw={"size": 10}` for drawdown statistics and
`barh_kw={"alpha": 0.7}` for distribution bar opacity.

Charts ignore known blocks used by other charts. Unknown names ending in
`_kw` emit a `UserWarning`. Matplotlib validates properties of the artists
actually drawn. Leave data, coordinates, transforms and tick axes to fincharts.
Use one spelling per property within a block, e.g. `lw` or `linewidth`.
Pass `plot_kw={"lw": 2}` directly instead of adding `lw` to a dictionary
already containing `linewidth`. To replace the transparent panel background,
pass `background_kw={"facecolor": "ivory"}`.

## Native Matplotlib styling

To skip ArcticGates, use a Matplotlib style context and optional overrides.

```python
with plt.style.context("ggplot"):
    fig, ax = plt.subplots()
    fc.cagr_trend(
        data,
        ax=ax,
        nyears=10,
        use_default_style=False,
        plot_kw={"marker": "D", "markevery": 3},
    )
```

In this mode, trend, growth and dispersion shading is omitted unless you supply `fill_kw`. Signed
bars use cycle colors C0 and C1 unless overridden. Palette cycle colors are
resolved at plot creation so figures can be saved outside the context. Chart geometry, including
the position of percentage guides and the central distribution axis, remains
under fincharts control.

### Withdrawal comparisons

Layer-specific keywords override shared properties. ArcticGates uses opaque
observations to cover the estimated hatch where the history is complete.
With `use_default_style=False`, estimated paths and bars still use dashes
and hatching to distinguish projections. Override them with
`estimated_plot_kw` and `estimated_bar_kw`. Use `plot_kw` for the shared
path width and `highlight_kw` for the minimum-only path. Set the highlight
color with `palette={"neutral": "teal"}` and align the rate label using
`annotation_kw={"ha": "left"}`.

```python
from fincharts.calculations import withdrawal_rates

observed, estimated = withdrawal_rates(data, 0)
style = {
    "estimated_plot_kw": {"ls": ":", "lw": 0.8},
    "estimated_bar_kw": {"hatch": "xx"},
    "legend_kw": {"loc": "upper left", "frameon": False},
}
fig, (lines, bars) = plt.subplots(2, figsize=(10, 10), layout="constrained")
fc.withdrawal_rates_lines(estimated, ax=lines, wr_real=observed, years=22, **style)
fc.withdrawal_rates_bars(estimated.loc[22], observed.loc[22], ax=bars, **style)
```

### CAGR heatmap

```python
fig, ax = plt.subplots(figsize=(10, 6), layout="constrained")
fc.cagr_map(
    data,
    ax=ax,
    show_data=True,
    heatmap_kw={"cmap": "RdBu", "lw": 0.3, "rasterized": True},
    cell_text_kw={"size": 6, "weight": "bold"},
    colorbar_kw={"drawedges": False},
    colorbar_label_kw={"color": "navy"},
    colorbar_tick_kw={"labelsize": 8},
)
```

By default, the map combines the negative and positive palette colors.
An explicit Matplotlib colormap name or object overrides these gradients.
With `use_default_style=False` and no palette or colormap, Matplotlib's
`image.cmap` applies. Choose a diverging map with at least eight colors.
Fincharts fixes the boundaries at −15, −10, −5, 0, 5, 10 and 15 percentage
points, including open-ended ranges on both sides. Leave normalization,
scale ticks and orientation to the chart. Use `colorbar_outline_kw` and
`colorbar_dividers_kw` to style the scale outline and interval separators.

## Improve chart readability

Use the [interactive gallery](gallery.md) to compare standard and compact
figures. Check your own charts at their final display size, especially
when changing fonts or exporting a report.

In the gallery's PortfolioCharts column, compare the CAGR trend with the
Aubergine version. The [PortfolioCharts style](../src/fincharts/styles/portfolio_charts.py) uses
`plot_kw` to fade most paths and `highlight_kw` to emphasize the two
extremes. In rolling returns, `reference_kw` keeps the guides faint
without changing the bars.

| If you see… | Try |
| --- | --- |
| Adjacent years touching in `invest_target_lines` | Reduce the tick labels with `xtick_kw={"labelsize": 8}` or widen the figure. |
| Percentages spilling outside `cagr_map` cells | Use `cell_text_kw={"size": 6}` or hide the values with `show_data=False`. |
| Crowded start years on a long CAGR map | Increase the figure height. The chart adjusts label spacing while keeping every row. |
| A target line that blends into the guides | Give it a stronger stroke with `reference_kw={"lw": 2}` in `invest_target_lines`. |

For compact withdrawal charts, put the metric in the title and pass
`ylabel=""` to leave room for percentage guides. Adjust the legend position
with `legend_kw={"loc": "upper left", "bbox_to_anchor": (0, 0.94), "frameon": False}`.

When you supply axes, your application controls the margins and panel
spacing. Use constrained layout to leave room for rotated year labels in
`rolling_returns` and between the two panels of `drawdowns_bars`.

```python
fig, axes = plt.subplots(2, figsize=(10, 7), layout="constrained")
fc.drawdowns_bars(axes, data)
```
