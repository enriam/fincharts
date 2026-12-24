# fincharts

Turn annual portfolio returns into Matplotlib charts that show how the starting year changes investment outcomes.

[![Version 0.1.2](https://img.shields.io/badge/version-0.1.2-526f86)](pyproject.toml)
[![Python 3.14+](https://img.shields.io/badge/python-3.14%2B-3776ab)](pyproject.toml)
[![MIT license](https://img.shields.io/badge/license-MIT-287d68)](LICENSE)

![Ten years of portfolio growth. Ending values range from 129,000 to 397,000 depending on the starting year.](docs/images/charts/value_growth.png)

*Same starting balance, same contributions, different starting years.* [See the code](#portfolio-growth).

[Installation](#installation) · [Quick start](#quick-start) · [Gallery](#gallery) · [Documentation](#documentation) · [License](#license)

Most fincharts plotting functions are based on the portfolio analysis charts at
[Portfolio Charts](https://www.portfoliocharts.com/). I built fincharts so anyone
could use these charts in their own portfolio research. I use them in
[qtaa](https://tactical-allocation.streamlit.app/) to analyze tactical asset
allocation (TAA) portfolios.

The **13 plotting functions** cover returns, drawdowns, portfolio growth,
investment targets and withdrawal rates. Pass a pandas Series and use the
built-in styles, or supply your own Matplotlib axes and styling options.

## Installation

With Python 3.14 or newer and Git installed, choose one of the following commands.

**pip**

```bash
python -m pip install git+https://github.com/enriam/fincharts.git
```

**uv** (inside a project)

```bash
uv add git+https://github.com/enriam/fincharts.git
```

## Quick start

Run the examples from the repository root. This README and the
[illustrated guides](docs/portfolio-charts.md#illustrated-guides) use the
[55 nominal annual returns](scripts/yearly_returns.csv) from 1971 through 2025.
If you installed the package separately, download the CSV and adjust the path below.

Plot the compound annual growth rate (CAGR) for every complete three-year window.
Each bar is labeled by the **first year** of the window.

```python
import matplotlib.pyplot as plt
import pandas as pd
import fincharts as fc

# Nominal returns are decimals (0.12 means 12%).
returns = pd.read_csv("scripts/yearly_returns.csv", index_col="Year")["Nominal"]
returns.index = pd.PeriodIndex(returns.index.astype(str), freq="Y")

fig, ax = plt.subplots(figsize=(10, 6), layout="constrained")
ax, rates = fc.rolling_returns(returns, ax=ax, periods=3)
plt.show()
```

![Three-year annualized returns by starting year, peaking at 27.7% for 1985.](docs/images/charts/rolling_returns.png)

ArcticGates is the default. To use [Aubergine](docs/styles.md#aubergine)
or [PortfolioCharts](docs/styles.md#portfoliocharts), pass the chart's
function name to `aubergine_style` or `portfolio_charts_style` respectively.

```python
from fincharts.styles import aubergine_style

fig, ax = plt.subplots(figsize=(10, 6), layout="constrained")
style = aubergine_style("rolling_returns")
ax, rates = fc.rolling_returns(returns, ax=ax, periods=3, **style)
plt.show()
```

## Gallery

Reuse the imports and `returns` from the quick start. Each example creates a new figure.

### Portfolio growth

To reproduce the opening chart with your data, start with 10,000 and add
10,000 at the beginning of each year from year two onward. Each line shows
one complete ten-year investment.

```python
fig, ax = plt.subplots(figsize=(10, 6), layout="constrained")
fc.value_growth(returns, ax=ax, initial=10_000, annual_in=10_000, nyears=10)
plt.show()
```

### Time to target

Starting with 10,000 and adding 5,000 a year from year two, how long did it take to reach 90,000?
Only starting years that reached the target appear.

![Time to reach 90,000 ranged from 6 to 12 years across 44 successful starting years.](docs/images/charts/invest_target_bars.png)

```python
fig, ax = plt.subplots(figsize=(10, 6), layout="constrained")
fc.invest_target_bars(returns, ax=ax, initial=10_000, annual_in=5_000, target=90_000)
plt.show()
```

### CAGR map

Read across a row to follow one investment over time. Read down a column
to compare starting years for the same holding period.

![Annualized returns for holding periods of 1 to 55 years. Red cells show losses and blue cells show gains.](docs/images/charts/cagr_map.png)

```python
fig, ax = plt.subplots(figsize=(10, 6), layout="constrained")
fc.cagr_map(returns, ax=ax, nyears=len(returns))
ax.set_aspect("equal")
fig.axes[1].tick_params(axis="x", labelsize=7)
durations = [1, *range(5, len(returns) + 1, 5)]
ax.set_xticks([year - 0.5 for year in durations], labels=durations)
plt.show()
```

### Drawdowns

How far did each investment fall below its initial value? The lines align
at the onset of losses. This example zooms in on the first four years.
Omit the axis limits if your portfolio has longer or deeper losses.

![Drawdowns measured from initial capital. The deepest loss was 7.7% and the longest span was two years.](docs/images/charts/drawdowns_lines.png)

```python
fig, ax = plt.subplots(figsize=(10, 6), layout="constrained")
fc.drawdowns_lines(returns, ax=ax, ylabel="Loss from initial value")
ax.set(xlim=(0, 4), ylim=(-0.12, 0))
ax.set_yticks([0, -0.03, -0.06, -0.09, -0.12])
plt.show()
```

### Dispersion around the long-term CAGR

How closely did individual ten-year investments follow the long-term growth
rate? The straight line shows constant growth on a logarithmic scale.

![Ten-year growth paths compared with steady growth at the 12.3% long-term CAGR.](docs/images/charts/dispersion.png)

```python
fig, ax = plt.subplots(figsize=(10, 6))
fc.dispersion(returns, ax=ax, nyears=10)
plt.show()
```

## Documentation

- [Chart interpretation](docs/portfolio-charts.md)
- [Calculations and worked examples](docs/calculations.md)
- [Styling guide and reference for all 13 charts](docs/styles.md#chart-reference)
- [Interactive chart gallery](docs/gallery.md)

## License

[MIT](LICENSE)
