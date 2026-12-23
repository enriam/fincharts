# Calculations

This guide explains how the 14 [portfolio charts](portfolio-charts.md) turn
annual returns into plotted values. Most charts call
[`fincharts.calculations`](../src/fincharts/calculations.py) directly.
For withdrawal charts, calculate the rates first and pass them to the plot.
Run the examples from the repository root using the [sample returns](../scripts/yearly_returns.csv).

## Annual returns and starting years

Supply annual **simple returns** in decimal form. A gain of 10% is `0.10`
and a loss of 5% is `-0.05`. Use a consistent basis throughout the series.
All monetary inputs must share the same currency and price basis.

Annual histories use decimal returns and one observation per consecutive year in
ascending order. Use a DatetimeIndex or an annual PeriodIndex for calendar-based
charts and cohort matrices. For dates without frequency metadata, the calendar
year is the annual label. Supply annual returns before calling these functions.
Missing years, repeated years and non-finite historical returns raise an error.
For a single path, `calculate_cagr`, `calculate_growth` and `safe_rates` also
accept consecutive integer positions, each representing one year. In
`safe_rates`, an unknown return makes its horizon and all subsequent horizons
unknown. Cohort matrices retain NaN for horizons beyond the available history.

A **cohort** is an investment beginning in a particular year. A history of
55 annual returns contains 51 complete five-year windows. The first uses
years 1–5, the second uses years 2–6 and the last uses years 51–55.

## Returns and compound growth

For a holding period of `n` years, multiply the annual growth factors to
obtain the value of one initial unit with no cash flows.

```text
growth factor = (1 + r₁) × (1 + r₂) × … × (1 + rₙ)
cumulative return = growth factor − 1
CAGR = growth factor^(1/n) − 1
```

For example, a 10% gain followed by a 10% loss leaves 0.99 per unit
invested. The cumulative loss is 1% and the compound annual growth rate
(CAGR) is about −0.50%.

| Chart | Calculation |
| --- | --- |
| `rolling_returns` | `rolling_cumrets` returns the growth factor for each complete window. `rolling_cagr` annualizes it and labels it by the first year. With `periods=1`, each bar is the annual return. |
| `cagr_map` | `cagr_matrix` repeats the calculation for every starting year (rows) and duration (columns). It stores percentages rounded to two decimals. |
| `cagr_trend` | Follow each row of the CAGR matrix through `nyears`. Keep only complete paths and highlight the highest and lowest CAGR at that horizon. |
| `distribution_of_returns` | Divide the number of annual returns in each bin by the sample size. The [chart](../src/fincharts/_distribution_of_returns.py) uses 10-percentage-point bins from −50% to 50%, plus two open-ended tails. Zero belongs to the nonnegative group. |

**Check the units.** `calculate_cagr` and `rolling_cagr` return decimals.
The corresponding cell in `cagr_matrix` contains a percentage.

```python
import pandas as pd
from fincharts import calculations as cal

returns = pd.read_csv("scripts/yearly_returns.csv", index_col="Year")["Nominal"]
returns.index = pd.PeriodIndex(returns.index.astype(str), freq="Y")
print(f"{cal.rolling_cumrets(returns, periods=2).loc['2022']:.4f}")  # 0.9233
print(f"{cal.rolling_cagr(returns, periods=2).loc['2022']:.4f}")     # -0.0391
print(cal.cagr_matrix(returns).loc["2022", 2])                       # -3.91
```

## Portfolio balances

`growth_matrix` puts elapsed years in rows and starting years in columns.
Row zero holds the initial capital. Each later row holds the closing
balance after applying that year's return.

### Annual contributions

Set `annual_in=0` to invest the initial capital without making further contributions.

`calculate_growth` and `cagr_growth` invest the initial capital at the start of
year 1. Starting in year 2, each year opens with the previous closing balance
plus the annual contribution (`annual_in`). The year's return applies to that
entire amount. Each reported year-end balance is measured before the next
contribution. `cagr_growth` also reports the initial capital at year 0.

For example, with initial capital of 1,000, annual contributions of 100 and a
10% annual return, year 1 closes at 1,100. Year 2 opens at 1,200 and closes
at 1,320.

### Growth and dispersion

All four charts use cohorts with a complete `nyears` history.

| Chart | Calculation |
| --- | --- |
| `size_growth` | Divide each balance by the initial capital. The multiple includes contributions. |
| `value_growth` | Divide each balance by 1,000 to display thousands of monetary units. |
| `dispersion` | Start with one unit and no contributions. Compare each path with `cagr_growth` at the full-history CAGR or a supplied decimal `cagr`. Label the starting years with the highest and lowest final values. |
| `deviation_from_cagr` | Use the same unit investment and the full-history CAGR. The label `Avg` shows the reference path's final value, calculated as `(1 + CAGR)^nyears`. |

For example, the balance of 1,320 above appears as 1.32 times initial
capital in `size_growth` and 1.32 thousand in `value_growth`. The contribution
accounts for part of that increase.

### Time to target

`years_to_goal` finds the first row in each column of `growth_matrix` where
the balance equals or exceeds the target. An initial balance that already
meets the target counts as year zero. In the example above, a target of
1,200 is first reached at the close of year two.

`invest_target_bars` shows the elapsed years for each successful start.
`invest_target_lines` draws each successful path through its first hit.
Both exclude starts that never reach the target within the available
history. **N** counts successful starts, so recent starts with limited
follow-up may be absent.

## Drawdowns and the Ulcer Index

`length_depth_drawdowns` compounds one unit from each starting year.
A loss occurs when the year-end value falls below that initial unit.

- `drawdowns_bars` shows the lowest cumulative return and the time from
  the first through the last losing year, inclusive. An intervening
  recovery does not reset the count. Both measures are zero for a cohort
  that never falls below its initial value.
- `drawdowns_lines` aligns the paths at the onset of losses. Each line
  starts at zero and follows cumulative returns relative to initial capital.

The [Ulcer Index](https://www.tangotools.com/ui/ui.htm) in `drawdowns_bars`
uses the full return history.
`ulcer_index(data, datatype="returns")` starts with one unit, tracks the
running peak and computes the root mean square of the percentage declines
from that peak. The initial observation contributes a zero to the average.

For example, a path of 1.00 → 1.20 → 1.08 stays above its initial capital.
Its cohort depth is zero, but the last observation is 10% below the peak.
The Ulcer Index is approximately 5.77 percentage points
(`sqrt((0² + 0² + 10²) / 3)`).

## Withdrawal rates

Each year starts with a fixed withdrawal. The remaining balance earns the
annual return. Starting with one unit, solve for the constant withdrawal
`w` that leaves the requested balance at the end of the chosen horizon.

```text
balance at year 0 = 1
closing balance = (previous balance − w) × (1 + annual return)
```

With nominal returns, the withdrawal stays fixed in nominal currency.
With inflation-adjusted returns, it stays fixed in purchasing power.
A negative rate means the target requires contributions.

| Function | Terminal balance input | Output |
| --- | --- | --- |
| `safe_rates` | `end_pct=0.25` retains 25% of initial capital. | Decimal withdrawal rates for each duration along one path. |
| `withdrawal_rates` | `preserve=25` retains the same 25%. | Observed and estimated rate matrices, with durations in rows and starting years in columns. |

For a 15-year retirement starting in 2000, both functions give the same
annual withdrawal rate when the target ending balance is 25% of initial
capital. Use the same starting year for both calculations.

```python
import pandas as pd
from fincharts import calculations as cal

returns = pd.read_csv("scripts/yearly_returns.csv", index_col="Year")["Nominal"]
returns.index = pd.PeriodIndex(returns.index.astype(str), freq="Y")
rates = cal.safe_rates(returns.loc["2000":], end_pct=0.25)
observed, estimated = cal.withdrawal_rates(returns, preserve=25)
print(f"{rates.loc[15]:.1%}", f"{observed.loc[15, '2000']:.1%}")  # 11.3% 11.3%
```

Both functions require observed returns above −100%. `withdrawal_rates`
includes only starts with at least 15 observed years. Beyond each start's
available history, the observed matrix contains `NaN`. The estimated matrix
extends the path using the full-history CAGR, rounded to four decimal places
unless rounding would imply a total loss. These projections depend on that
assumption.

### Projection horizon

The keyword-only argument `max_years` defaults to 40. Both matrices have
`max(len(data), max_years)` rows. A longer projection adds durations while
keeping the same starting years and the same rates for existing durations.
With 55 annual returns, the default result still covers all 55 years.

For example, the [gallery](gallery.md) has 55 annual returns and 41 eligible
starting years. For a 40-year retirement, the 16 starts from 1971 through
1986 have complete histories. The last eligible start, 2011, has 15 observed
returns and needs 25 projected returns.

- `withdrawal_rates_bars` compares starting years for one duration. Pass
  the corresponding rows, for example `estimated.loc[15]` and `observed.loc[15]`.
- `withdrawal_rates_lines` compares durations using the full matrices.
  The highlighted minimum at each duration comes from the estimated matrix
  and can include projected returns.
  See [choosing the retirement window](charts/withdrawal-rates.md#choosing-the-retirement-window)
  to display a different range.
