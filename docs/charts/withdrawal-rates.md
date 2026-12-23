# Withdrawal rates

How much could I have withdrawn from my portfolio every year if I had
retired in 2000? Would my answer have been much different had I retired
just a few years later?

## By retirement year

![Withdrawal rates for a 22-year retirement by starting year, with hatching for projected results.](../images/charts/withdrawal_rates_bars.png)

In `withdrawal_rates_bars` I have allowed for 22 years of retirement and
set the amount to leave at the end to zero. I withdraw the same amount at
the beginning of each year. Each bar expresses that amount as a percentage
of my initial capital.

The first retirement years have a complete 22-year history. For the
hatched bars, we have at least 15 years of returns and use the full
series' CAGR to fill in the missing years.

## By length of retirement

![Withdrawal paths by retirement length, with a minimum of 7.7% at 22 years.](../images/charts/withdrawal_rates_lines.png)

Now follow the dots in `withdrawal_rates_lines`. Each gives the lowest
rate across the starting years for that length of retirement. At 22 years
the dot corresponds to the shortest bar above. Solid lines use observed
returns and dashed extensions use estimates.

The chart spans **15 to 40 years** by default. With 55 years
of returns, the first 16 retirement years have a complete 40-year history.
Later starts need projections to reach year 40. The dots and the boundary between
the two shaded areas follow the lowest estimated rate at each duration.

The 7.7% minimum comes from the 2009 start and includes five projected
years. The [sample returns](../../scripts/yearly_returns.csv) are nominal. To study withdrawals
of constant purchasing power, use inflation-adjusted returns. See the
[withdrawal calculations](../calculations.md#withdrawal-rates) for the
assumptions behind both views.

## Choosing the retirement window

Suppose I want to compare retirements lasting 20 to 50 years and highlight
year 35. First I ask for projections through year 50. Then I select the
part of the chart I want to see.

```python
import matplotlib.pyplot as plt
import pandas as pd
import fincharts as fc
from fincharts.calculations import withdrawal_rates

# Run from the repository root.
returns = pd.read_csv("scripts/yearly_returns.csv", index_col="Year")["Nominal"]
returns.index = pd.PeriodIndex(returns.index.astype(str), freq="Y")
observed, estimated = withdrawal_rates(returns, preserve=0, max_years=50)
fc.withdrawal_rates_lines(estimated, wr_real=observed, xmin=20, xmax=50, years=35)
plt.show()
```

`xmin` and `xmax` change the visible years. The calculation still requires
at least 15 observed years per starting year. If estimates are missing
for any year in the visible range, the chart raises `ValueError`.

[All guides and sample data](../portfolio-charts.md#illustrated-guides)

Note: You can find a detailed explanation of this chart at [Portfolio Charts - Withdrawal Rates](https://portfoliocharts.com/charts/withdrawal-rates/)
