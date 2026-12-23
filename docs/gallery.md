# Chart gallery

Compare 13 charts in three styles and two sizes.
The gallery uses [55 nominal annual returns](../scripts/yearly_returns.csv)
from 1971 through 2025.

Browse the [illustrated chart guides](portfolio-charts.md#illustrated-guides)
to explore the ArcticGates examples directly.

## Generate the gallery

Run the [gallery script](../scripts/gallery.py) from the repository root.
It reads `scripts/yearly_returns.csv` by default.

```bash
MPLBACKEND=Agg uv run python scripts/gallery.py
```

Open `build/gallery/index.html` in a browser. The file embeds all
78 images, so you can view it offline. Individual PNGs are in the same folder.

To refresh the 14 shared PNGs in `docs/images/charts/`, add `--update-docs`.
The extra image is the 15-year `deviation_from_cagr` example in the
[dispersion guide](charts/dispersion.md). The gallery shows only `dispersion`.
The README and chart guides share these illustrations.
Check the accompanying figures and dates before publishing a different series.

To use another CSV, pass its path as a positional argument. Use columns
named `Year` and `Nominal`, with one row per consecutive year in ascending
order. Enter four-digit years and simple decimal returns above −100%
(0.12 means 12%). The withdrawal bars require at least 22 years of data.

## Explore the charts

Select a chart from the menu to jump to its three versions.

| Column | Style |
| --- | --- |
| ArcticGates | Built-in defaults for each chart |
| Application | The shared `APPLICATION_STYLE` dictionary in [the gallery script](../scripts/gallery.py) |
| Matplotlib | Native Matplotlib settings with `use_default_style=False` |

Toggle **Compact** to switch between the chart's standard size and 640 × 420
pixels. Click any chart to enlarge it. Red notes flag possible layout issues.
See the [readability tips](styles.md#improve-chart-readability) for ways to
adjust labels, margins and annotations.
