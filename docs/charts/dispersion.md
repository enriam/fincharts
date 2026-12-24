# Dispersion

When I want to estimate how much my investment might be worth in ten years,
I can compound the initial capital at the portfolio's long-term CAGR.
How close would that estimate have come to the amount I actually received?

![Ten-year growth of one unit for different starting years compared with steady growth at the long-term CAGR.](../images/charts/dispersion.png)

The straight line in `dispersion` is my estimate. The logarithmic scale
makes constant compound growth look like a straight line. The other lines
show what happened to one unit invested at the beginning of each year.

## Choose the annotations

By default, `annotations="years"` identifies the starting years with the
highest and lowest final balances over ten years. To compare those extremes
with a steady growth estimate over fifteen years, use the same function.

```python
fc.dispersion(returns, nyears=15, annotations="reference")
```

**Ref** is the final value of one unit compounded at the full-history CAGR
or at a rate you supply with `cagr`. Both modes use all complete cohorts
for the extremes, even when `show_years` limits the visible paths.

[All guides and sample data](../portfolio-charts.md#illustrated-guides)

Note: You can find a detailed explanation of this chart at [Portfolio Charts - Target Accuracy](https://portfoliocharts.com/charts/target-accuracy/)
