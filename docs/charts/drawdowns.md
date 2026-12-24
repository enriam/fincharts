# Drawdowns

If I had started investing in 2022, how much would I have lost?
How long would I have had to wait to recover my initial capital?

## By starting year

![Drawdown duration and depth by starting year. The 2022 investment had the longest and deepest loss.](../images/charts/drawdowns_bars.png)

Look at 2022 in `drawdowns_bars`. After two years I was 7.7% below my
starting capital. By the end of the third year I had recovered it.
The upper panel counts the recovery year, so the 2022 bar reaches **3**.
Had the series ended in 2023, the loss would still be open and the bar
would show only the two observed years. The lower panel shows the deepest loss.

## By years since the first loss

![Losses relative to starting capital aligned at the onset of each drawdown.](../images/charts/drawdowns_lines.png)

With `drawdowns_lines` we put all the investments that suffered a loss
on the same time scale. The vertical line marks the longest observed
duration. Here it falls at year 3, the first annual close back above
initial capital for the 2022 investment. The exact date of recovery
within that year is unknown.

ArcticGates and Aubergine shade the area between zero and the lowest
visible path. The shading follows crossings between paths and stops where
the plotted line reaches zero. It resumes if losses return. In this example
the shaded area ends just before year 3, while the duration marker stays
at the observed year-end. PortfolioCharts leaves the area unshaded.

Both views measure losses against the amount originally invested. The
[Ulcer Index](../calculations.md#drawdowns-and-the-ulcer-index) in the upper
panel measures declines from successive portfolio highs.

[All guides and sample data](../portfolio-charts.md#illustrated-guides)

Note: You can find a detailed explanation of this chart at [Portfolio Charts - Drawdowns](https://portfoliocharts.com/charts/drawdowns/)
