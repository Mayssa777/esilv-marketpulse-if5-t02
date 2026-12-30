import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

from src.analytics.performance import (
    base_100,
    cumulative_performance,
    daily_returns,
    relative_performance,
    summary_table,
)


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


def test_relative_performance_excludes_benchmark_and_computes_pp():
    df = _sample_wide_df()
    result = relative_performance(df, "^IXIC")

    expected = pd.DataFrame(
        {
            "MSFT": [0.0, 10.0, 51.0, 80.0],
            "NVDA": [0.0, -10.0, 11.0, -20.0],
        },
        index=df.index,
    )

    assert list(result.columns) == ["MSFT", "NVDA"]
    assert_frame_equal(result, expected)


def test_relative_performance_is_zero_when_instrument_matches_benchmark():
    dates = pd.date_range("2026-01-01", periods=3, freq="D", name="date")
    df = pd.DataFrame(
        {
            "^IXIC": [100.0, 110.0, 121.0],
            "SAME": [200.0, 220.0, 242.0],
            "DOUBLE": [50.0, 75.0, 100.0],
        },
        index=dates,
    )

    result = relative_performance(df, "^IXIC")
    assert (result["SAME"] == 0.0).all()
    assert result.loc[dates[-1], "DOUBLE"] == pytest.approx(79.0)


def test_summary_table_values_and_units():
    df = _sample_wide_df()
    table = summary_table(df, "^IXIC")

    assert list(table.index) == ["^IXIC", "MSFT", "NVDA"]
    assert list(table.columns) == [
        "Performance cumulée (%)",
        "Rendement journalier moyen (%)",
        "Écart face à l'indice (%)",
    ]

    assert table.loc["^IXIC", "Performance cumulée (%)"] == pytest.approx(20.0)
    assert table.loc["MSFT", "Performance cumulée (%)"] == pytest.approx(100.0)
    assert table.loc["NVDA", "Performance cumulée (%)"] == pytest.approx(0.0)

    expected_mean_msft = ((0.20 + 0.25 + (200.0 / 150.0 - 1.0)) / 3) * 100
    assert table.loc["MSFT", "Rendement journalier moyen (%)"] == pytest.approx(expected_mean_msft)

    assert pd.isna(table.loc["^IXIC", "Écart face à l'indice (%)"])
    assert table.loc["MSFT", "Écart face à l'indice (%)"] == pytest.approx(80.0)
    assert table.loc["NVDA", "Écart face à l'indice (%)"] == pytest.approx(-20.0)
