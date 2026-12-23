import matplotlib.pyplot as plt
import pandas as pd
import pytest

from fincharts import distribution_of_returns


@pytest.mark.parametrize("values", [[0, 0], [2, 0]])
def test_distribution_accepts_integer_returns(values):
    """Render integer observations and count values above 100% in the upper tail."""
    history = pd.Series(values)
    fig, ax = plt.subplots()
    try:
        fig.patch.set_alpha(0)
        distribution_of_returns(history, ax)
        fig.canvas.draw()
        labels = [text.get_text() for text in ax.get_yticklabels()]
        assert all(bar.get_alpha() == 0.7 for bar in ax.containers[0])
        widths = {
            label: bar.get_width()
            for label, bar in zip(labels, ax.containers[0], strict=True)
        }
        assert widths["[0%, 10%)"] == (0.5 if 2 in values else 1)
        assert widths[">= 50%"] == (0.5 if 2 in values else 0)
        assert ax.spines["bottom"].get_visible()
        assert ax.xaxis.get_zorder() > ax.spines["bottom"].get_zorder()
        coordinate, position = ax.spines["bottom"].get_position()
        rows = dict(zip(labels, ax.get_yticks(), strict=True))
        assert coordinate == "data"
        assert position == (rows["[-10%, 0%)"] + rows["[0%, 10%)"]) / 2
        axis_y = ax.transData.transform((0, position))[1]
        for label in ax.get_xticklabels():
            assert label.get_bbox_patch().get_facecolor() == (1, 1, 1, 1)
            bounds = label.get_window_extent()
            assert (bounds.y0 + bounds.y1) / 2 == pytest.approx(axis_y)
        assert sum(widths.values()) == 1
        assert ax.get_xlim() == (0, 0.5 if 2 in values else 1)
        assert ax.get_title() == "Distribution of Annual Returns"
        assert "2 annual returns" in ax.texts[-1].get_text()
        pd.testing.assert_series_equal(history, pd.Series(values))
    finally:
        plt.close(fig)


def test_benchmark_rows_and_titles_in_separate_figures():
    """Match the app's equal-size panels and its late replacement of each title."""
    figures = []
    try:
        strategy_data = pd.Series([0.02, 0.03, -0.02])
        benchmark_data = pd.Series([-0.32, 0.55])
        for title, values, other in [
            ("Strategy", strategy_data, benchmark_data),
            ("Benchmark", benchmark_data, strategy_data),
        ]:
            fig, ax = plt.subplots(figsize=(6.4, 4.2))
            figures.append(fig)
            distribution_of_returns(values, ax, compare_with=other)
            ax.set_title(title, fontsize=16)
            fig.canvas.draw()
            summary = ax.texts[-1].get_window_extent()
            assert ax.title.get_window_extent().y0 > summary.y1
            assert summary.y0 > ax.containers[0][0].get_window_extent().y1

        strategy, benchmark = [fig.axes[0] for fig in figures]
        assert strategy.get_xlim() == benchmark.get_xlim() == (0, 0.7)
        assert [t.get_text() for t in strategy.get_yticklabels()] == [
            t.get_text() for t in benchmark.get_yticklabels()
        ]
        for left, right in zip(
            strategy.containers[0], benchmark.containers[0], strict=True
        ):
            assert left.get_window_extent().intervaly == pytest.approx(
                right.get_window_extent().intervaly
            )
    finally:
        for fig in figures:
            plt.close(fig)


def test_negative_tail_and_boundary():
    fig, ax = plt.subplots()
    try:
        distribution_of_returns(pd.Series([-1.1, -1.0, -0.51, -0.5]), ax)
        assert [label.get_text() for label in ax.get_yticklabels()][:2] == [
            "< -50%",
            "[-50%, -40%)",
        ]
        assert [bar.get_width() for bar in ax.containers[0]][:2] == [0.75, 0.25]
    finally:
        plt.close(fig)
