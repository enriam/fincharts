import matplotlib.pyplot as plt
import pandas as pd
import pytest

from fincharts import size_growth, value_growth


@pytest.mark.parametrize(
    "chart, divisor", [(size_growth, 10_000.25), (value_growth, 1000)]
)
def test_fractional_capital_and_small_contributions(chart, divisor):
    """Preserve the amounts invested before scaling each cohort's ending balance."""
    initial, contribution = 10_000.25, 400.25
    returns = pd.Series(
        [0.0, 0.25, 0.0], index=pd.period_range("2000", periods=3, freq="Y")
    )
    fig, ax = plt.subplots()
    try:
        _, high, low = chart(returns, ax, initial, contribution, nyears=2)
        assert high == pytest.approx((initial + contribution) * 1.25 / divisor)
        assert low == pytest.approx((initial * 1.25 + contribution) / divisor)
        fig.canvas.draw()
    finally:
        plt.close(fig)


def test_growth_multiple_requires_positive_initial_capital():
    """Reject a zero denominator before calculating growth multiples."""
    returns = pd.Series([0.1], index=pd.period_range("2000", periods=1, freq="Y"))
    with pytest.raises(ValueError, match="initial"):
        size_growth(returns, initial=0)


@pytest.mark.parametrize("chart, divisor", [(size_growth, 2000), (value_growth, 1000)])
def test_growth_without_periodic_contributions(chart, divisor):
    """Compound the initial capital alone for each two-year cohort."""
    history = pd.Series(
        [0.25, -0.2, 0.1], index=pd.period_range("2000", periods=3, freq="Y")
    )
    fig, ax = plt.subplots()
    try:
        _, high, low = chart(history, ax, initial=2000, annual_in=0, nyears=2)
        assert high == pytest.approx(2000 / divisor)
        assert low == pytest.approx(1760 / divisor)
        fig.canvas.draw()
        with pytest.raises(ValueError, match="annual_in"):
            chart(history, ax, initial=2000, annual_in=-1, nyears=2)
    finally:
        plt.close(fig)


def test_size_growth_labels_show_distinct_extrema():
    """Label each ending multiple just to the right of its marker."""
    history = pd.Series(
        [0.25, -0.5], index=pd.period_range("2000", periods=2, freq="Y")
    )
    fig, ax = plt.subplots(figsize=(6, 3.8))
    try:
        size_growth(history, ax, annual_in=0, nyears=1)
        fig.canvas.draw()
        labels = {text.get_text().strip(): text for text in ax.texts}
        for label, ending_multiple in (("Max: [x1.2]", 1.25), ("Min: [x0.5]", 0.5)):
            text = labels[label]
            assert text.get_position() == pytest.approx((1.01, ending_multiple))
            assert text.get_transform() is ax.transData
            assert text.get_ha() == "left"
            assert text.get_va() == "center"
    finally:
        plt.close(fig)


@pytest.mark.parametrize("chart, expected", [(size_growth, 10), (value_growth, 100)])
@pytest.mark.parametrize("native", [False, True])
@pytest.mark.parametrize("change", [0.0, -0.001])
def test_growth_endpoint_labels(chart, expected, native, change):
    """Merge exact ties only and separate nearby labels after resizing."""
    history = pd.Series(
        [0.0] * 10 + [change], index=pd.period_range("2000", periods=11, freq="Y")
    )
    fig, ax = plt.subplots(layout="constrained")
    try:
        _, high, low = chart(
            history,
            ax,
            nyears=10,
            use_default_style=not native,
            stat_text_kw={"size": 11},
        )
        assert high == expected
        assert low == pytest.approx(expected * (1 + change))
        for size in [(10, 6), (6.4, 4.2)]:
            fig.set_size_inches(*size)
            fig.canvas.draw()
            if change == 0:
                (label,) = ax.texts
                assert str(expected) in label.get_text()
            else:
                upper, lower = ax.texts
                assert lower.get_window_extent().y1 < upper.get_window_extent().y0
                assert lower.get_position()[1] == low
            assert all(t.get_window_extent().x1 <= fig.bbox.x1 for t in ax.texts)
    finally:
        plt.close(fig)
