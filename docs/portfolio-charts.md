# Portfolio charts

See [Calculations](calculations.md) for input conventions, formulas and
worked examples for each chart family.

## Illustrated guides

The [gallery](gallery.md) and these guides use [55 nominal annual returns](../scripts/yearly_returns.csv)
from 1971 through 2025. The illustrations use the ArcticGates style.

| Chart | Question |
| --- | --- |
| [Annual returns](charts/annual-returns.md) | How often did the portfolio lose money? |
| [Rolling returns](charts/rolling-returns.md) | What did I earn over three years? |
| [Drawdowns](charts/drawdowns.md) | How deep were the losses and how long did they last? |
| [Dispersion](charts/dispersion.md) | How close did my balance come to the long-term growth path? |
| [CAGR map](charts/cagr-map.md) | Which starting years and holding periods produced losses? |
| [CAGR trend](charts/cagr-trend.md) | How did annualized returns change as I stayed invested? |
| [Growth potential](charts/growth-potential.md) | How much could I accumulate in ten years? |
| [Investment target](charts/investment-target.md) | How long did it take to reach my goal? |
| [Withdrawal rates](charts/withdrawal-rates.md) | How much could I withdraw each year? |

## Chart Descriptions

**Returns**
This chart shows the annual returns in the supplied series.

**Distribution of Returns**
Horizontal bars show the share of annual returns in each return range. Every strategy uses the same interval rows. The frequency axis extends to the smallest multiple of 10 percentage points covering the tallest bar. For benchmark panels, pass the other series as `compare_with` in each call to use the larger peak for both axes. The summary gives the sample size and the shares of negative and nonnegative returns.

**Rolling Returns**
For how long do you think you will be holding your portfolio? This are the returns investors obtained depending on the investment starting year.

**Drawdowns**
How much financial pain can you bear? And for how long? This is what investors have faced with this portfolio.

In the "Years Invested" view each line represents the drawdown of one starting year without specifying which, and shows the depth as well as the length of such drawdown.

In the "Start Year" view you can see the same info by each starting year. To measure this pain, we use the [Ulcer Index](https://www.tangotools.com/ui/ui.htm), which takes into account both the losses and their duration. Both views count the recovery year after the last loss if observed. Open losses count only through the final observation.

**Dispersion**
We often use the annualized return (or CAGR) of a portfolio to get an approximate idea of what we can earn from an investment. But how reliable is that expectation?

In the graph, the thicker straight line shows the portfolio's growth based on the long-term annualized return. What is that long-term CAGR? The one you can see in the "CAGR Map" chart, expanded to the maximum and data display enabled, at the end of the first row. In that chart, the figure is rounded for space reasons, but in this one, you can see its value with a higher accuracy.

With the year selector, we adjust the duration we would like for our investment, and in the chart, we can see all the investments that have lasted at least those many years and how much they have deviated from the growth as calculated using the long-term CAGR.

Note: The logarithmic scale on the Y-axis is used to represent the CAGR growth as a straight line, allowing us to more naturally visualize the deviations.

**CAGR Map**
Paraphrasing *The Lord of the Rings*, I would say this is "...one chart to rule them all". The CAGR Map is the most comprehensive visualization of all, the topographic map of an investment portfolio.

The first column shows us the returns the portfolio achieved each year. As we move to the right, we see the evolution of the CAGR as the number of years invested increases.

If we want to see the annualized returns of the portfolio for each starting year and after a certain number of years invested, this is shown in each column.

Back to the rows and the red cells indicate drawdowns. We can see both the loss and duration of the drawdowns.

But perhaps the true visual power of this chart is best appreciated when viewed globally, without focusing on specific data, but rather on the intensity of the reds and blues. Here, we can perceive, at a glance, the character of an investment portfolio: its resilience or sensitivity to different economic contexts, the speed of recovery after a downturn, and its ability to take advantage of favorable winds...

**Potential Growth**
This chart shows the growth of the portfolio after a certain number of years invested, starting with an initial capital and making annual contributions of a certain amount. All investments with a duration of at least the selected number of years are displayed.

Playing with the investment years, the capital we would start with and the annual contributions we could make, we can generate more realistic expectations about the potential growth of this portfolio.

**Investment Target**
This is another way to set realistic expectations with a portfolio. Starting with an initial capital and annual contributions, now instead of selecting the number of years for the investment to find the final value it could reach (as in the "Growth Potential" chart), we will set a target value and then study how many years it would realistically take to achieve it.

There are two ways to visualize the information: by the starting year, showing how the time needed to reach the target has varied for each starting year, and by years invested, where all the evolution lines for the investments are overlaid in the chart.

In both visualizations, the parameter **N** indicates the number of times the target has been achieved by this portfolio.

**Withdrawal Rates**
The withdrawal rate (WR) is the percentage of the initial portfolio value withdrawn at the start of the first year. Each subsequent withdrawal also takes place at the start of the year.

The calculation takes into account the length of retirement (for example, 40 years) and the percentage of initial capital you want to preserve at the end of that period, which can be zero.

With inflation-adjusted returns, annual withdrawals maintain the purchasing power of the first withdrawal. In current euros, this means adjusting the first withdrawal each year for cumulative inflation since retirement began. The target ending balance is also expressed in terms of the initial capital’s purchasing power.

With nominal returns, the withdrawal amount stays fixed in nominal terms. The target ending balance is also nominal.

To build the Withdrawal Rates chart, we will use investments that have been in place for 15 or more years, as there is historical evidence that those first 15 years are determinant in the performance of the resulting WR. [What Returns Are Safe Withdrawal Rates REALLY Based Upon](https://www.kitces.com/blog/what-returns-are-safe-withdrawal-rates-really-based-upon/)

Additionally, we need to make future projections to estimate the possible evolution of some investments that have not yet lasted the whole retirement period. To do the projection, we need the future returns
of an investment, which is impossible to predict. However, we do have one metric that can provide a fairly realistic estimate: the long-term **CAGR**.

This is the method used by Portfolio Charts and which I have followed. You can read a detailed explanation in this article: [How to Harness the Flowing Nature of Withdrawal Rates Math](https://portfoliocharts.com/2024/03/15/how-to-harness-the-flowing-nature-of-withdrawal-rate-math/)

Within the view by *Start Year*, hatched bars represent estimations based on the long-term CAGR. In the view by *Years Invested*, the solid lines represents real data and the dashed lines estimated data.


## Matplotlib keyword styles

Compare the three styles in the [interactive gallery](gallery.md).

All 13 charts accept reusable dictionaries of native Matplotlib arguments.
Choose how much of ArcticGates to keep.

- Omit style keywords or pass `**default_style` for the built-in appearance.
- Pass `**portfolio_charts_style("rolling_returns")` for [PortfolioCharts](styles.md#portfoliocharts), using the name of the chart you call.
- Pass `**aubergine_style("rolling_returns")` for [Aubergine](styles.md#aubergine), using the same naming convention.
- Pass only the blocks you want to change for a partial override.
- Set `use_default_style=False` in your application dictionary to start from
  Matplotlib settings.

Pass explicit axes when composing a report. Most single-panel charts reuse
the current pyplot axes when available. The application controls the layout
of supplied figures. Use `layout="constrained"` to reserve space for labels.

```python
import matplotlib.pyplot as plt
import fincharts as fc
import pandas as pd

data = pd.read_csv("scripts/yearly_returns.csv", index_col="Year")["Nominal"]
data.index = pd.PeriodIndex(data.index.astype(str), freq="Y")
app_style = {
    "title_kw": {"loc": "left", "fontsize": 15, "fontstyle": "italic"},
    "plot_kw": {"lw": 0.8, "alpha": 0.6, "solid_capstyle": "round"},
    "highlight_kw": {"linewidth": 2, "marker": "o", "markevery": 3},
    "palette": {"positive": "#006865", "negative": "#943c76"},
    "bar_kw": {"width": 0.65},
    "barh_kw": {"hatch": "//", "alpha": 0.8},
}

fig, axes = plt.subplots(3, figsize=(10, 15), layout="constrained")
fc.cagr_trend(data, ax=axes[0], nyears=10, **app_style)
fc.rolling_returns(data, ax=axes[1], periods=5, **app_style)
fc.distribution_of_returns(data, ax=axes[2], **app_style)
fig.savefig("returns.png")
```

Each block overrides individual defaults. Nested values such as `bbox` are
replaced as a unit. Import `default_style` from [fincharts.styles](../src/fincharts/styles/__init__.py). Treat it and its
alias `arctic_gates_style` as templates. To derive a variant without mutating
them, use `default_style | {"plot_kw": default_style["plot_kw"] | {"alpha": 0.5}}`.
Passing only the overrides is usually simpler. For example, the investment
target has a stronger stroke than auxiliary guides. Pass
`reference_kw={"lw": 2, "alpha": 0.9}` to change it. A newly constructed
block supplies explicit values, even if they match the common guide style.

See the [style guide](styles.md) for per-chart templates, precedence,
native Matplotlib contexts and a [chart-by-chart reference](styles.md#chart-reference).
The [gallery](gallery.md) compares the three styles across 13 charts.
