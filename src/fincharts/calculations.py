# fincalc.py has functions to calculate financial data that will be
# visualized with finchart.py graph functions

from typing import Literal

import numpy as np
import pandas as pd

from ._validation import finite_values, validate_annual_index

# -----------------------------------------------------------------------


def cagr_matrix(data: pd.Series) -> pd.DataFrame:
    """Calculate annualized returns for every start year and holding period.

    Parameters
    ----------
    data
        Annual simple returns in decimal units, indexed by consecutive dates
        or periods in ascending yearly order.

    Returns
    -------
    matrix : pandas.DataFrame
        CAGR in percent rounded to two decimals, with start years in rows and
        durations in columns. Incomplete windows contain NaN.
    """
    index = validate_annual_index(data.index)
    factors = 1 + finite_values(data)
    n = len(data)
    matrix = np.full((n, n), np.nan)
    durations = np.arange(1, n + 1)
    for start in range(n):
        growth = factors[start:].cumprod()
        matrix[start, : n - start] = growth ** (1 / durations[: n - start]) - 1
    return pd.DataFrame(
        np.round(100 * matrix, 2), index=_annual_periods(index), columns=durations
    )


# -----------------------------------------------------------------------


def calculate_cagr(pf_returns: pd.Series) -> float:
    """Calculate the compound annual growth rate over the full history.

    Parameters
    ----------
    pf_returns
        Annual simple returns in decimal units, indexed by consecutive years
        or integer positions.

    Returns
    -------
    cagr : float
        Geometric mean of the annual growth factors minus one, in decimal
        units.
    """

    validate_annual_index(pf_returns.index, positional=True)
    values = finite_values(pf_returns)
    return float((1 + values).prod() ** (1 / len(values)) - 1)


# -----------------------------------------------------------------------


def cagr_growth(
    cagr: float,
    initial: float,
    years: int,
    annual_in: float = 0,
) -> pd.Series:
    """Project balances at a constant compound annual growth rate.

    Parameters
    ----------
    cagr
        Constant annual growth rate in decimal units.
    initial
        Capital invested at the start of year one.
    years
        Number of years to compound, including zero for the initial balance
        alone.
    annual_in
        Contribution added before each annual return from year two onward, in
        the same units as initial.

    Returns
    -------
    balances : pandas.Series
        Initial capital at year zero followed by each year-end balance.

    Raises
    ------
    ValueError
        Initial capital or the number of years is negative.
    """

    # --- CHECK ARGS
    if initial < 0:
        msg = 'argument "initial" must be positive'
        raise ValueError(msg)
    if years < 0:
        msg = 'argument "years" must be positive'
        raise ValueError(msg)

    portfolio_values = [initial]  # to store value for each year
    value = initial

    for year in range(1, years + 1):
        if year > 1:
            value += annual_in
        value = value * (1 + cagr)  # add return for the year
        portfolio_values.append(value)

    # Create an index for the years
    year_index = range(years + 1)

    # Convert the list to a pandas Series
    return pd.Series(portfolio_values, index=year_index)


# -----------------------------------------------------------------------


def calculate_growth(
    returns: pd.Series,
    initial: float,
    annual_in: float,
) -> pd.Series:
    """Compound annual returns and contributions over one investment path.

    Parameters
    ----------
    returns
        Annual simple returns in decimal units, indexed by consecutive years
        or integer positions.
    initial
        Capital invested at the start of year one.
    annual_in
        Contribution added before each annual return from year two onward, in
        the same units as initial.

    Returns
    -------
    balances : pandas.Series
        Year-end balances indexed like the input returns, before the next
        contribution.
    """

    validate_annual_index(returns.index, positional=True)
    portfolio_values = []  # to store values for each year
    value = initial

    first_year = True
    for return_rate in finite_values(returns):
        # don't add annual contribution the 1st year
        if first_year:
            first_year = False
        else:
            value += annual_in

        value *= 1 + return_rate  # add annual return
        portfolio_values.append(value)

    return pd.Series(portfolio_values, index=returns.index)


# -----------------------------------------------------------------------


def length_depth_drawdowns(
    data: pd.Series,
) -> tuple[pd.Series, pd.Series, pd.DataFrame]:
    """Measure losses relative to each cohort's initial investment.

    Parameters
    ----------
    data
        Annual simple returns in decimal units, indexed by consecutive dates
        or periods in ascending yearly order.

    Returns
    -------
    lengths : pandas.Series
        Years from the first year-end loss through the first year-end at
        or above initial capital after the last loss, inclusive. Open
        losses count through the final observation. Interim recoveries
        do not reset the count. Cohorts without losses have duration zero.
    depths : pandas.Series
        Lowest cumulative decimal return by start year, or zero if there was
        no loss.
    drawdowns : pandas.DataFrame
        Cumulative returns for cohorts with losses. Each column starts at its
        first loss and continues through the last observation, padded with
        NaN.
    """
    index = validate_annual_index(data.index)
    years = index.year
    factors = 1 + finite_values(data)
    lengths = pd.Series(0, index=years, dtype="int64")
    depths = pd.Series(0.0, index=years)
    paths = {}
    for start, year in enumerate(years):
        cumulative = np.cumprod(factors[start:]) - 1
        losses = np.flatnonzero(cumulative < 0)
        if losses.size:
            first, last = losses[0], losses[-1]
            # Include the recovery year only when it has been observed.
            end = min(last + 1, len(cumulative) - 1)
            lengths.iloc[start] = end - first + 1
            depths.iloc[start] = cumulative.min()
            paths[year] = pd.Series(cumulative[first:])

    return lengths, depths, pd.DataFrame(paths)


# -----------------------------------------------------------------------


def rolling_cagr(data: pd.Series, periods: int = 10) -> pd.Series:
    """Calculate annualized returns over complete rolling windows.

    Parameters
    ----------
    data
        Annual simple returns in decimal units, indexed by consecutive dates
        or periods in ascending yearly order.
    periods
        Window length in years, from one through the number of observations.

    Returns
    -------
    rates : pandas.Series
        Decimal compound annual growth rates indexed by the first year of each
        window.
    """
    return rolling_cumrets(data, periods) ** (1 / periods) - 1


def _annual_periods(index: pd.DatetimeIndex | pd.PeriodIndex) -> pd.PeriodIndex:
    """Normalize annual labels for indexing cohort results.

    Parameters
    ----------
    index
        Annual date or period labels in chronological order.

    Returns
    -------
    periods : pandas.PeriodIndex
        Original annual periods or calendar years derived from datetime
        labels.
    """
    if isinstance(index, pd.PeriodIndex):
        return index
    return index.to_period("Y")


def rolling_cumrets(data: pd.Series, periods: int = 10) -> pd.Series:
    """Compound the gross returns in each complete rolling window.

    Parameters
    ----------
    data
        Annual simple returns in decimal units, indexed by consecutive dates
        or periods in ascending yearly order.
    periods
        Window length in years, from one through the number of observations.

    Returns
    -------
    factors : pandas.Series
        Products of one plus each annual return, indexed by window start year.
        A factor of 1.10 represents a 10% cumulative gain.
    """
    index = validate_annual_index(data.index)
    factors = 1 + finite_values(data)
    if not 1 <= periods <= len(data):
        raise ValueError('Argument "periods" must be in [1, len(data)]')
    windows = np.lib.stride_tricks.sliding_window_view(factors, periods)
    return pd.Series(windows.prod(axis=1), index=_annual_periods(index[: len(windows)]))


def growth_matrix(data: pd.Series, initial: float, annual_in: float) -> pd.DataFrame:
    """Build a balance history for each investment start year.

    Parameters
    ----------
    data
        Annual simple returns in decimal units, indexed by consecutive dates
        or periods in ascending yearly order.
    initial
        Capital invested at the start of year one.
    annual_in
        Contribution added before each annual return from year two onward, in
        the same units as initial.

    Returns
    -------
    growth : pandas.DataFrame
        Columns identify start years. Row zero contains initial capital and
        later rows contain year-end balances. Unobserved durations contain
        NaN.

    Raises
    ------
    ValueError
        Initial capital or contributions are negative, or the annual history
        is invalid.
    """
    # --- CHECK ARGS
    if initial < 0:
        msg = 'argument "initial" must be positive'
        raise ValueError(msg)
    if annual_in < 0:
        msg = 'argument "annual_in" must be nonnegative'
        raise ValueError(msg)

    # --- CALCULATIONS
    index = validate_annual_index(data.index)
    growth_matrix = pd.DataFrame()

    for i, year in enumerate(index.year):
        returns = data.iloc[i:].reset_index(drop=True)
        growth_matrix[year] = calculate_growth(
            returns,
            initial,
            annual_in,
        )
    # add row 0 with all years starting with portfolio value = initial
    row_0 = pd.DataFrame(initial, index=[0], columns=growth_matrix.columns)
    growth_matrix = pd.concat([row_0, growth_matrix]).reset_index(
        drop=True,
    )

    return growth_matrix


# -----------------------------------------------------------------------
def round_to_multiple(x: float, base: float, precision: int) -> float:
    """Round a value to the nearest multiple of a given spacing.

    Parameters
    ----------
    x
        Value to round.
    base
        Nonzero spacing between successive multiples.
    precision
        Number of decimal places for the final rounding step.

    Returns
    -------
    rounded : float
        Nearest multiple rounded to the requested decimal precision. Halfway
        quotients round to the nearest even integer.
    """
    return round(base * round(float(x) / base), precision)


# -----------------------------------------------------------------------


def _withdrawal_rates_for_path(returns: np.ndarray, goal: float) -> np.ndarray:
    """Solve for a constant annual withdrawal at each retirement horizon.

    Parameters
    ----------
    returns
        Consecutive annual decimal returns greater than -1.
    goal
        Terminal balance as a fraction of initial capital.

    Returns
    -------
    rates : numpy.ndarray
        Withdrawal fractions of initial capital for horizons of one year
        through the full path. Each withdrawal precedes the annual return.
    """
    log_growth = np.log1p(returns).cumsum()
    # Present value of one unit withdrawn at each year's start.
    log_annuity = np.logaddexp.accumulate(np.r_[0.0, -log_growth[:-1]])
    if goal == 0:
        return np.exp(-log_annuity)
    return np.exp(-log_annuity) - goal * np.exp(-log_growth - log_annuity)


def safe_rates(data: pd.Series, end_pct: float) -> pd.Series:
    """Calculate sustainable withdrawals along a single return path.

    Parameters
    ----------
    data
        Annual simple returns in decimal units, indexed by consecutive years
        or integer positions. Observed returns must exceed -1. Use real
        returns for constant purchasing power.
    end_pct
        Fraction of initial capital to retain at the end, from 0 to 1.

    Returns
    -------
    rates : pandas.Series
        Beginning-of-year withdrawals as fractions of initial capital, indexed
        by duration starting at one. Negative rates require contributions. The
        first missing return and all later horizons yield NaN.

    Raises
    ------
    ValueError
        The annual index is invalid, an observed return is infinite or at most
        -1, or end_pct is outside the finite range from 0 to 1.
    """
    validate_annual_index(data.index, positional=True)
    returns = data.to_numpy(dtype=float, na_value=np.nan)
    if np.isinf(returns).any() or (returns <= -1).any():
        raise ValueError("Returns must be greater than -100% and cannot be infinite")
    if not np.isfinite(end_pct) or not 0 <= end_pct <= 1:
        raise ValueError("end_pct must be a fraction between 0 and 1")
    rates = np.full(len(returns), np.nan)
    missing = np.flatnonzero(np.isnan(returns))
    observed = int(missing[0]) if missing.size else len(returns)
    if observed:
        rates[:observed] = _withdrawal_rates_for_path(returns[:observed], end_pct)
    return pd.Series(rates, index=pd.RangeIndex(1, len(data) + 1))


# -----------------------------------------------------------------------


def ulcer_index(
    data: pd.Series, datatype: Literal["prices", "returns"] = "prices"
) -> float:
    """Measure the root mean square drawdown from running price peaks.

    Parameters
    ----------
    data
        Finite price levels or decimal simple returns in chronological order.
    datatype
        Use "prices" for price levels or "returns" to compound decimal returns
        from an initial value of one.

    Returns
    -------
    ui : float
        Ulcer Index in percentage points. For return inputs the calculation
        includes the initial unit balance.
    """

    # UI is calculated with price data. If data type is 'returns', the
    # values have to be converted to prices.

    # --- DATA TYPE = prices
    finite_values(data)
    if datatype == "prices":
        prices = data.copy()
    # --- DATA TYPE = returns -> convert returns tu prices
    elif datatype == "returns":
        # calculate cummulative returns
        cum_rets = (1 + data).cumprod()  # = to prices when initial value is 1
        # build a start row, insert it in first place and reset index
        start_row = pd.Series([1], index=[data.index[0]])
        # prices = start_row.append(cum_rets).reset_index(drop=True)
        prices = pd.concat([start_row, cum_rets], ignore_index=True)

    # --- CALCULATE ULCER INDEX
    peaks = prices.cummax()
    drawdowns = (prices / peaks - 1) * 100
    sum_sqr_dd = (drawdowns**2).sum()  # sum of square drawdowns
    return (sum_sqr_dd / len(prices)) ** 0.5


# -----------------------------------------------------------------------
def withdrawal_rates(
    data: pd.Series, preserve: float, *, max_years: int = 40
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Calculate observed and projected withdrawal rates by cohort.

    Parameters
    ----------
    data
        Annual simple returns in decimal units, indexed by consecutive dates
        or periods in ascending yearly order. Supply at least 15 returns
        greater than -1. Use real returns for constant purchasing power.
    preserve
        Percentage of initial capital to retain at retirement end. Values are
        bounded to the range 0 to 100.
    max_years
        Project through this retirement duration in years. Both matrices
        retain the full history if it is longer than the requested duration.

    Returns
    -------
    observed : pandas.DataFrame
        Annual withdrawal fractions of initial capital. Rows are durations in
        years and columns are start years with at least 15 observations.
        Unobserved durations contain NaN.
    estimated : pandas.DataFrame
        Same layout with missing horizons extended at the full-history CAGR,
        rounded to four decimals unless rounding would imply a total loss.
        Withdrawals occur at the start of each year.

    Raises
    ------
    ValueError
        The history has fewer than 15 consecutive annual observations, returns
        are nonfinite or at most -1, preserve is nonfinite, or max_years
        is not a positive integer.
    """
    if not pd.api.types.is_integer(max_years) or max_years < 1:
        raise ValueError("max_years must be a positive integer")
    if len(data) < 15:
        raise ValueError("At least 15 annual returns are required")
    index = validate_annual_index(data.index)
    years = index.year
    returns = finite_values(data)
    if (returns <= -1).any():
        raise ValueError("Historical returns must be greater than -100%")
    if not np.isfinite(preserve):
        raise ValueError("preserve must be finite")
    goal = min(1, max(0, preserve / 100))
    full_cagr = float(np.expm1(np.log1p(returns).mean()))
    cagr = round(full_cagr, 4)
    if cagr == -1:
        # Keep a positive growth factor when rounding would imply total loss.
        cagr = full_cagr

    n = len(returns)
    starts = np.arange(n - 15 + 1)
    horizon = max(n, int(max_years))
    durations = np.arange(1, horizon + 1)
    projected = np.empty((horizon, len(starts)))
    # The latest eligible start has exactly 15 observed returns.
    extended = np.r_[returns, np.full(horizon - 15, cagr)]
    for start in starts:
        projected[:, start] = _withdrawal_rates_for_path(
            extended[start : start + horizon], goal
        )
    estimated = pd.DataFrame(
        projected, index=durations, columns=years[: len(starts)].astype(str)
    )
    observed = estimated.where(durations[:, None] <= n - starts)
    return observed, estimated


# -----------------------------------------------------------------------
def years_to_goal(growth: pd.DataFrame, goal: float) -> pd.Series:
    """Find the first time each successful cohort reaches the target.

    Parameters
    ----------
    growth
        Balances by elapsed year, including year zero, with one column per
        start year.
    goal
        Target balance in the same units as growth.

    Returns
    -------
    durations : pandas.Series
        Elapsed years indexed by successful start year. Zero denotes an
        immediate hit. The result is empty if no cohort reaches the target.
    """
    reached = growth.ge(goal)
    successful = reached.loc[:, reached.any()]
    if successful.empty:
        return pd.Series(index=successful.columns, dtype="int64")
    return successful.idxmax().astype("int64")
