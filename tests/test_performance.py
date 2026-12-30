import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

from src.analytics.performance import base_100, cumulative_performance, daily_returns


def _sample_wide_df() -> pd.DataFrame:
    dates = pd.date_range("2026-01-01", periods=4, freq="D", name="date")
    return pd.DataFrame(
        {
            "^IXIC": [1000.0, 1100.0, 990.0, 1200.0],
            "MSFT": [100.0, 120.0, 150.0, 200.0],
            "NVDA": [50.0, 50.0, 55.0, 50.0],
        },
        index=dates,
    )


def test_daily_returns_matches_hand_calculation():
    df = _sample_wide_df()
    result = daily_returns(df)

    expected = pd.DataFrame(
        {
            "^IXIC": [0.10, -0.10, 1200.0 / 990.0 - 1.0],
            "MSFT": [0.20, 0.25, 200.0 / 150.0 - 1.0],
            "NVDA": [0.0, 0.10, 50.0 / 55.0 - 1.0],
        },
        index=df.index[1:],
    )

    assert len(result) == len(df) - 1
    assert_frame_equal(result, expected)


def test_cumulative_performance_starts_at_zero_and_doubles_to_one():
    df = _sample_wide_df()
    result = cumulative_performance(df)

    expected = pd.DataFrame(
        {
            "^IXIC": [0.0, 0.10, -0.01, 0.20],
            "MSFT": [0.0, 0.20, 0.50, 1.00],
            "NVDA": [0.0, 0.0, 0.10, 0.0],
        },
        index=df.index,
    )

    assert (result.iloc[0] == 0.0).all()
    assert result.loc[df.index[-1], "MSFT"] == pytest.approx(1.0)
    assert_frame_equal(result, expected)


def test_base_100_starts_at_100_for_all_series():
    df = _sample_wide_df()
    result = base_100(df)

    expected = pd.DataFrame(
        {
            "^IXIC": [100.0, 110.0, 99.0, 120.0],
            "MSFT": [100.0, 120.0, 150.0, 200.0],
            "NVDA": [100.0, 100.0, 110.0, 100.0],
        },
        index=df.index,
    )

    assert (result.iloc[0] == 100.0).all()
    assert_frame_equal(result, expected)
