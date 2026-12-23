"""Validation of financial time series before calendar-based calculations."""

from itertools import pairwise
from typing import Literal, overload

import numpy as np
import pandas as pd


@overload
def validate_annual_index(
    index: pd.Index, *, positional: Literal[False] = False
) -> pd.DatetimeIndex | pd.PeriodIndex:
    """Check that annual observations are consecutive and chronological.

    Parameters
    ----------
    index
        Annual date or period labels in chronological order.
    positional
        Keep False to require annual dates or periods.

    Returns
    -------
    index : pandas.Index
        Original index after validation, preserving its labels and frequency.

    Raises
    ------
    ValueError
        The index is empty, contains gaps or duplicates, or uses unsupported
        labels or frequency.
    """
    ...


@overload
def validate_annual_index(index: pd.Index, *, positional: bool) -> pd.Index:
    """Check that annual observations are consecutive and chronological.

    Parameters
    ----------
    index
        Annual date or period labels in chronological order.
    positional
        Allow consecutive integer labels as an alternative to annual dates or
        periods.

    Returns
    -------
    index : pandas.Index
        Original index after validation, preserving its labels and frequency.

    Raises
    ------
    ValueError
        The index is empty, contains gaps or duplicates, or uses unsupported
        labels or frequency.
    """
    ...


def validate_annual_index(index: pd.Index, *, positional: bool = False) -> pd.Index:
    """Check that annual observations are consecutive and chronological.

    Parameters
    ----------
    index
        Annual date or period labels in chronological order.
    positional
        Allow consecutive integer labels as an alternative to annual dates or
        periods.

    Returns
    -------
    index : pandas.Index
        Original index after validation, preserving its labels and frequency.

    Raises
    ------
    ValueError
        The index is empty, contains gaps or duplicates, or uses unsupported
        labels or frequency.
    """
    if index.empty:
        raise ValueError("Expected a nonempty annual history")
    if isinstance(index, (pd.DatetimeIndex, pd.PeriodIndex)):
        if index.hasnans or not np.all(np.diff(index.year) == 1):
            raise ValueError(
                "Expected one observation per consecutive year in ascending order"
            )
        if isinstance(index, pd.PeriodIndex):
            if not isinstance(index.freq, pd.offsets.YearEnd) or index.freq.n != 1:
                raise ValueError("Expected annual periods")
        elif index.freq is not None:
            # Even a single dated observation can carry a monthly or daily frequency.
            annual_offsets = (
                pd.offsets.YearBegin,
                pd.offsets.YearEnd,
                pd.offsets.BYearBegin,
                pd.offsets.BYearEnd,
                pd.offsets.FY5253,
            )
            quarter_offsets = (
                pd.offsets.QuarterBegin,
                pd.offsets.QuarterEnd,
                pd.offsets.BQuarterBegin,
                pd.offsets.BQuarterEnd,
            )
            month_offsets = (
                pd.offsets.MonthBegin,
                pd.offsets.MonthEnd,
                pd.offsets.BusinessMonthBegin,
                pd.offsets.BusinessMonthEnd,
            )
            freq = index.freq
            if not any(
                isinstance(freq, offsets) and freq.n == count
                for offsets, count in (
                    (annual_offsets, 1),
                    (quarter_offsets, 4),
                    (month_offsets, 12),
                )
            ):
                raise ValueError("Expected an annual datetime frequency")
    elif not (
        positional
        and pd.api.types.is_integer_dtype(index.dtype)
        and not index.hasnans
        and all(b == a + 1 for a, b in pairwise(index))
    ):
        raise ValueError(
            "Expected annual dates or consecutive integer years"
            if positional
            else "Expected an annual date index"
        )
    return index


def finite_values(data: pd.Series) -> np.ndarray:
    """Validate and extract finite numeric observations.

    Parameters
    ----------
    data
        Nonempty series of numeric observations.

    Returns
    -------
    values : numpy.ndarray
        Floating-point values in the original order.

    Raises
    ------
    ValueError
        The series is empty or contains missing or infinite values.
    """
    values = data.to_numpy(dtype=float, na_value=np.nan)
    if not values.size or not np.isfinite(values).all():
        raise ValueError("Expected a nonempty series of finite observations")
    return values


def complete_cohort_count(history_length: int, nyears: int) -> int:
    """Count start years with a complete investment horizon.

    Parameters
    ----------
    history_length
        Number of consecutive annual observations.
    nyears
        Investment horizon in years, from one through the length of the
        history.

    Returns
    -------
    count : int
        Number of overlapping windows that fit in the history.

    Raises
    ------
    ValueError
        The horizon is shorter than one year or exceeds the available history.
    """
    if not 1 <= nyears <= history_length:
        raise ValueError("nyears must be between 1 and the number of annual returns")
    return history_length - nyears + 1
