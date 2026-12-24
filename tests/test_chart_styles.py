"""Public chart templates must reproduce the existing implicit defaults."""

from copy import deepcopy

import pandas as pd
import pytest
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.colors import to_rgba
from matplotlib.figure import Figure

import fincharts as fc
from fincharts import styles
from fincharts.calculations import withdrawal_rates

DATA = pd.Series(
    [0.12, -0.07, 0.03, 0.15, -0.04, 0.08] * 4,
    index=pd.period_range("2000", periods=24, freq="Y"),
)


def render(chart, style):
    fig = Figure(figsize=(7, 5), layout="constrained")
    canvas = FigureCanvasAgg(fig)
    if chart is fc.drawdowns_bars:
        chart(fig.subplots(2), DATA, **style)
    elif chart in (fc.withdrawal_rates_lines, fc.withdrawal_rates_bars):
        observed, estimates = withdrawal_rates(DATA, 0)
        if chart is fc.withdrawal_rates_lines:
            chart(estimates, ax=fig.subplots(), years=18, wr_real=observed, **style)
        else:
            chart(estimates.loc[18], observed.loc[18], ax=fig.subplots(), **style)
    else:
        chart(DATA, ax=fig.subplots(), **style)
    canvas.draw()
    return bytes(canvas.buffer_rgba())


@pytest.mark.parametrize(
    "chart",
    [
        fc.cagr_trend,
        fc.size_growth,
        fc.value_growth,
        fc.dispersion,
        fc.rolling_returns,
        fc.distribution_of_returns,
        fc.drawdowns_lines,
        fc.drawdowns_bars,
        fc.invest_target_lines,
        fc.invest_target_bars,
        fc.withdrawal_rates_lines,
        fc.withdrawal_rates_bars,
        fc.cagr_map,
    ],
)
def test_chart_template_matches_defaults(chart):
    template = getattr(styles, f"{chart.__name__}_style")
    original = deepcopy(template)
    assert template.keys() == styles.default_style.keys()
    expected = render(chart, {})
    assert render(chart, styles.default_style) == expected
    assert render(chart, template) == expected
    assert template == original
    for factory in (styles.portfolio_charts_style, styles.aubergine_style):
        assert render(chart, factory(chart.__name__)) != expected
    assert render(chart, {}) == expected


def test_templates_keep_independent_blocks():
    assert styles.default_style is styles.arctic_gates_style
    assert styles.cagr_trend_style["plot_kw"] is not styles.default_style["plot_kw"]
    assert (
        styles.drawdowns_bars_style["summary_kw"]["bbox"]
        is not (styles.invest_target_bars_style["summary_kw"]["bbox"])
    )
    assert styles.drawdowns_bars_style["bar_kw"]["alpha"] == 0.5
    assert styles.withdrawal_rates_bars_style["bar_kw"]["width"] == 0.3
    assert styles.drawdowns_lines_style["title_kw"]["pad"] == 26
    assert styles.invest_target_lines_style["reference_kw"]["linewidth"] == 1.5


def test_trend_uses_chart_template_without_mutating_it(monkeypatch):
    # The one-year marker is added to a local block, not to the template.
    template = styles.cagr_trend_style
    monkeypatch.setitem(template["plot_kw"], "linewidth", 3)
    ax = Figure().subplots()
    fc.cagr_trend(DATA, ax, nyears=1, **styles.default_style)
    assert ax.lines[0].get_linewidth() == 3
    assert ax.lines[0].get_marker() == "o"
    assert "marker" not in template["plot_kw"]
    custom = Figure().subplots()
    fc.cagr_trend(DATA, custom, nyears=1, plot_kw={"lw": 2})
    assert custom.lines[0].get_linewidth() == 2


@pytest.mark.parametrize("role", ["negative", "neutral"])
def test_pilot_callouts_follow_palette_unless_box_is_supplied(role):
    def draw(**overrides):
        ax = Figure().subplots()
        if role == "negative":
            style = styles.drawdowns_lines_style | overrides
            fc.drawdowns_lines(DATA, ax, **style)
        else:
            style = styles.withdrawal_rates_bars_style | overrides
            rates = pd.Series([0.04, 0.05, 0.06], index=[2000, 2001, 2002])
            fc.withdrawal_rates_bars(rates, rates, ax, **style)
        return ax.texts[0]

    options = {"palette": {role: "purple"}}
    original = deepcopy(options)
    label = draw(**options)
    assert label.get_bbox_patch().get_facecolor() == to_rgba("purple")
    assert label.get_bbox_patch().get_edgecolor() == to_rgba("purple")
    assert draw(**options, stat_text_kw={"bbox": None}).get_bbox_patch() is None
    box = {"facecolor": "gold", "edgecolor": "navy"}
    custom = draw(**options, stat_text_kw={"bbox": box, "size": 12})
    assert custom.get_bbox_patch().get_facecolor() == to_rgba("gold")
    assert custom.get_fontsize() == 12
    assert box == {"facecolor": "gold", "edgecolor": "navy"}
    assert options == original


def test_withdrawal_explicit_bar_properties_override_chart_width():
    rates = pd.Series([0.04, 0.05, 0.06], index=[2000, 2001, 2002])
    style = {
        "bar_kw": styles.default_style["bar_kw"].copy(),
        "estimated_bar_kw": {"width": 0.7},
        "xtick_kw": {"rotation": 30},
    }
    original = deepcopy(style)
    ax = fc.withdrawal_rates_bars(rates, rates, Figure().subplots(), **style)
    estimated, observed = ax.containers
    assert estimated.patches[0].get_width() == pytest.approx(0.7)
    assert observed.patches[0].get_width() == pytest.approx(0.5)
    assert {t.get_rotation() for t in ax.get_xticklabels()} == {30}
    assert style == original


@pytest.mark.parametrize(
    "chart",
    [fc.size_growth, fc.value_growth, fc.dispersion],
)
def test_shared_growth_helpers_select_the_calling_chart_template(chart, monkeypatch):
    """Distinguish templates that currently share the same visual defaults."""
    template = getattr(styles, f"{chart.__name__}_style")
    monkeypatch.setitem(template["plot_kw"], "linewidth", 3)
    monkeypatch.setitem(template["title_kw"], "color", "navy")
    monkeypatch.setitem(template["grid_kw"], "color", "gold")
    original = deepcopy(template)

    ax, *_ = chart(DATA, ax=Figure().subplots(), **styles.default_style)
    assert ax.lines[0].get_linewidth() == 3
    assert ax.title.get_color() == "navy"
    assert ax.get_xgridlines()[0].get_color() == "gold"

    custom, *_ = chart(DATA, ax=Figure().subplots(), plot_kw={"lw": 0.7})
    assert custom.lines[0].get_linewidth() == 0.7
    assert custom.title.get_color() == "navy"
    assert template == original


def test_annual_guides_use_chart_template_and_allow_overrides(monkeypatch):
    template = styles.rolling_returns_style
    monkeypatch.setitem(template["grid_kw"], "color", "navy")
    monkeypatch.setitem(template["ytick_kw"], "labelcolor", "purple")
    ax, _ = fc.rolling_returns(
        DATA, Figure().subplots(), periods=1, **styles.default_style
    )
    assert {line.get_color() for line in ax.lines} == {"navy"}
    assert {label.get_color() for label in ax.texts} == {"purple"}
    custom, _ = fc.rolling_returns(
        DATA,
        Figure().subplots(),
        periods=1,
        reference_kw={"c": "gold"},
        guide_text_kw={"color": "teal"},
        xtick_kw={"rotation": 30},
    )
    assert {line.get_color() for line in custom.lines} == {"gold"}
    assert {label.get_color() for label in custom.texts} == {"teal"}
    assert {tick.get_rotation() for tick in custom.get_xticklabels()} == {30}


def test_distribution_template_contrast_and_annotation_priority(monkeypatch):
    template = styles.distribution_of_returns_style
    monkeypatch.setitem(template["inside_annotation_kw"], "color", "navy")
    monkeypatch.setitem(template["outside_annotation_kw"], "color", "purple")
    data = pd.Series([0.05, 0.05, 0.05, -0.05])
    ax = fc.distribution_of_returns(data, Figure().subplots(), **styles.default_style)
    assert {t.get_text(): t.get_color() for t in ax.texts[:-1]} == {
        "25.0%": "purple",
        "75.0%": "navy",
    }
    custom = fc.distribution_of_returns(
        data,
        Figure().subplots(),
        annotation_kw={"color": "teal"},
        inside_annotation_kw={"color": "orange"},
    )
    assert {t.get_color() for t in custom.texts[:-1]} == {"teal"}


@pytest.mark.parametrize("chart", [fc.drawdowns_bars, fc.invest_target_bars])
def test_duration_summary_uses_template_background_and_palette_border(
    chart, monkeypatch
):
    template = getattr(styles, f"{chart.__name__}_style")
    monkeypatch.setitem(template["summary_kw"]["bbox"], "facecolor", "ivory")
    original = deepcopy(template)

    def draw(**options):
        fig = Figure()
        if chart is fc.drawdowns_bars:
            return chart(fig.subplots(2), DATA, **options)[0].texts[-1]
        return chart(DATA, fig.subplots(), target=90000, **options)[0].texts[0]

    label = draw(**(template | {"palette": {"positive": "teal"}}))
    assert label.get_color() == "teal"
    assert label.get_bbox_patch().get_edgecolor() == to_rgba("teal")
    assert label.get_bbox_patch().get_facecolor() == to_rgba("ivory")
    assert draw(summary_kw={"bbox": None}).get_bbox_patch() is None
    assert template == original


def test_target_reference_uses_chart_width_unless_explicitly_overridden(monkeypatch):
    monkeypatch.setitem(
        styles.invest_target_lines_style["reference_kw"], "linewidth", 3
    )
    ax, *_ = fc.invest_target_lines(DATA, Figure().subplots(), **styles.default_style)
    assert ax.lines[0].get_linewidth() == 3
    custom, *_ = fc.invest_target_lines(
        DATA,
        Figure().subplots(),
        reference_kw=styles.default_style["reference_kw"].copy(),
    )
    assert (
        custom.lines[0].get_linewidth()
        == styles.default_style["reference_kw"]["linewidth"]
    )


def test_withdrawal_axis_label_sizes() -> None:
    observed, estimates = withdrawal_rates(DATA, 0)
    lines, _ = fc.withdrawal_rates_lines(estimates, Figure().subplots(), years=22)
    bars = fc.withdrawal_rates_bars(
        estimates.loc[22], observed.loc[22], Figure().subplots()
    )
    for ax in (lines, bars):
        assert ax.xaxis.label.get_fontsize() == 9
        assert ax.yaxis.label.get_fontsize() == 9


def test_withdrawal_lines_hide_ticks_and_mark_selected_year() -> None:
    observed, estimates = withdrawal_rates(DATA, 0)
    ax, _ = fc.withdrawal_rates_lines(
        estimates, Figure().subplots(), years=22, wr_real=observed
    )
    for axis in (ax.xaxis, ax.yaxis):
        assert axis.get_ticklabels()
        for tick in axis.get_major_ticks() + axis.get_minor_ticks():
            assert tick.tick1line.get_markersize() == 0
            assert tick.tick2line.get_markersize() == 0
            assert tick.gridline.get_visible()
            assert (
                tick.gridline.get_linewidth()
                == styles.dispersion_style["grid_kw"]["linewidth"]
            )
            assert tick.gridline.get_alpha() == 0.65
    guide = ax.lines[-1]
    assert list(guide.get_xdata()) == [22, 22]
    assert list(guide.get_ydata()) == [0, 1]
    assert guide.get_linestyle() == ":"


def test_withdrawal_annotation_keeps_template_fill_and_tracks_highlight(monkeypatch):
    template = styles.withdrawal_rates_lines_style
    monkeypatch.setitem(template["annotation_kw"]["bbox"], "facecolor", "ivory")
    monkeypatch.setitem(template["estimated_plot_kw"], "linewidth", 2)
    original = deepcopy(template)
    observed, estimates = withdrawal_rates(DATA, 0)
    ax, _ = fc.withdrawal_rates_lines(
        estimates,
        Figure().subplots(),
        years=18,
        wr_real=observed,
        **(styles.default_style | {"palette": {"neutral": "purple"}}),
    )
    box = ax.texts[0].get_bbox_patch()
    assert box.get_facecolor() == to_rgba("ivory")
    assert box.get_edgecolor() == to_rgba("purple")
    assert ax.lines[0].get_linewidth() == 2

    custom, _ = fc.withdrawal_rates_lines(
        estimates,
        Figure().subplots(),
        years=18,
        wr_real=observed,
        estimated_plot_kw={"lw": 0.6},
        annotation_kw={"bbox": None, "ha": "right"},
    )
    assert custom.lines[0].get_linewidth() == 0.6
    assert custom.texts[0].get_bbox_patch() is None
    assert custom.texts[0].get_ha() == "right"
    assert template == original


def test_map_template_and_overrides_preserve_scale(monkeypatch):
    template = styles.cagr_map_style
    monkeypatch.setitem(template["heatmap_kw"], "cmap", "RdBu")
    monkeypatch.setitem(template["colorbar_label_kw"], "color", "purple")
    original = deepcopy(template)
    ax, matrix = fc.cagr_map(DATA, Figure().subplots(), **styles.default_style)
    mesh = ax.collections[0]
    assert mesh.cmap.name == "RdBu"
    assert mesh.colorbar.ax.xaxis.label.get_color() == "purple"
    custom, result = fc.cagr_map(
        DATA,
        Figure().subplots(),
        heatmap_kw={"cmap": "viridis"},
        colorbar_label_kw={"c": "navy"},
    )
    other = custom.collections[0]
    assert other.cmap.name == "viridis"
    assert other.colorbar.ax.xaxis.label.get_color() == "navy"
    assert list(other.colorbar.get_ticks()) == list(mesh.colorbar.get_ticks())
    pd.testing.assert_frame_equal(matrix, result)
    assert template == original


@pytest.mark.parametrize(
    "chart, pad",
    [
        (fc.rolling_returns, 40),
        (fc.drawdowns_bars, 35),
        (fc.invest_target_bars, 25),
        (fc.withdrawal_rates_bars, 40),
    ],
)
def test_native_year_layout_respects_application_overrides(chart, pad):
    def draw(**style):
        fig = Figure()
        if chart is fc.drawdowns_bars:
            return chart(fig.subplots(2), DATA, use_default_style=False, **style)[0]
        if chart is fc.withdrawal_rates_bars:
            rates = pd.Series([0.04, 0.05, 0.06], index=[2000, 2001, 2002])
            return chart(rates, rates, fig.subplots(), use_default_style=False, **style)
        return chart(DATA, ax=fig.subplots(), use_default_style=False, **style)[0]

    native = draw()
    assert native.yaxis.labelpad == pad
    assert {t.get_rotation() for t in native.get_xticklabels()} == {90}
    custom = draw(xtick_kw={"rotation": 30}, ylabel_kw={"labelpad": 12})
    assert custom.yaxis.labelpad == 12
    assert {t.get_rotation() for t in custom.get_xticklabels()} == {30}


def test_native_withdrawal_layers_can_be_enabled_independently():
    observed, estimated = withdrawal_rates(DATA, 0)
    ax, _ = fc.withdrawal_rates_lines(
        estimated,
        Figure().subplots(),
        wr_real=observed,
        years=18,
        use_default_style=False,
        grid_kw={"color": "teal"},
        plot_kw={"ls": ":"},
    )
    assert ax.lines[0].get_linestyle() == "--"
    assert ax.lines[estimated.shape[1]].get_linestyle() == ":"
    assert ax.yaxis.get_minor_ticks()[0].gridline.get_color() == "teal"
    assert len(ax.collections) == 2  # minimum and selected duration markers


@pytest.mark.parametrize("chart", [fc.dispersion, fc.size_growth, fc.value_growth])
def test_negative_growth_paths_are_subdued(chart):
    data = pd.Series([-0.2, -0.1, 0.1, 0.2], index=DATA.index[:4])
    options = {} if chart is fc.dispersion else {"annual_in": 0}
    ax, *_ = chart(data, ax=Figure().subplots(), nyears=2, **options)
    red = styles.default_style["palette"]["negative"]
    negative = [line for line in ax.lines if line.get_color() == red]
    assert negative and all(line.get_alpha() == 0.5 for line in negative)
    assert any(line.get_alpha() == 1 for line in ax.lines if line.get_color() != red)


def test_portfolio_charts_independent_overrides():
    style = styles.portfolio_charts_style("drawdowns_lines")
    style["xtick_kw"]["labelsize"] = 11
    style["palette"]["positive"] = "black"
    assert style["ytick_kw"]["labelsize"] == 8
    fresh = styles.portfolio_charts_style("drawdowns_lines")
    ax = fc.drawdowns_lines(DATA, Figure().subplots(), **fresh)
    assert to_rgba(ax.lines[0].get_color()) == to_rgba("#C0504D")
    assert ax.yaxis.label.get_color() == "#595959"
    assert ax.get_ygridlines()[0].get_color() == "#DCDCDC"
    assert not ax.collections
    assert "fill_kw" in styles.portfolio_charts_style("withdrawal_rates_lines")


@pytest.mark.parametrize(
    "factory", [styles.portfolio_charts_style, styles.aubergine_style]
)
def test_optional_style_rejects_unknown_chart(factory):
    with pytest.raises(ValueError, match="Unknown chart"):
        factory("drawdown_lines")


def test_aubergine_independent_overrides():
    style = styles.aubergine_style("drawdowns_lines")
    style["palette"]["positive"] = "black"
    style["xtick_kw"]["labelsize"] = 12
    assert style["ytick_kw"]["labelsize"] == 8
    fresh = styles.aubergine_style("drawdowns_lines")
    ax = fc.drawdowns_lines(DATA, Figure().subplots(), **fresh)
    assert ax.get_facecolor() == to_rgba("#FCF9F3")
    assert to_rgba(ax.lines[0].get_color()) == to_rgba("#B4451D")
    assert ax.get_title(loc="left") == "Drawdowns"
    assert not any(spine.get_visible() for spine in ax.spines.values())
