import pandas as pd

from src.config import TICKERS
from src.data.prepare import align_series, check_quality, to_wide


def test_to_wide_and_order():
    long_df = pd.DataFrame(
        {
            "date": ["2025-01-02", "2025-01-01", "2025-01-01", "2025-01-01"],
            "ticker": ["MSFT", "NVDA", "^IXIC", "MSFT"],
            "adj_close": [101.0, 200.0, 5000.0, 100.0],
        }
    )

    wide = to_wide(long_df)

    assert wide.index.is_monotonic_increasing
    assert not wide.index.has_duplicates
    assert list(wide.columns) == TICKERS


def test_align_series_unaligned_and_missing_dates():
    wide_df = pd.DataFrame(
        {
            "INDICE": [5000.0, 5010.0, 5020.0],
            "A": [100.0, None, 102.0],
            "B": [200.0, 201.0, None],
        },
        index=pd.to_datetime(["2025-01-01", "2025-01-02", "2025-01-03"]),
    )

    aligned = align_series(wide_df)

    assert len(aligned) == 1
    assert not aligned.isna().any().any()
    assert aligned.index[0] == pd.Timestamp("2025-01-01")


def test_check_quality_empty_dataframe():
    empty_df = pd.DataFrame(columns=["INDICE", "A", "B"])
    messages = check_quality(empty_df)

    assert any("vide" in msg.lower() for msg in messages)


def test_check_quality_duplicate_dates():
    dup_df = pd.DataFrame(
        {
            "INDICE": [5000.0, 5000.0],
            "A": [100.0, 100.0],
            "B": [200.0, 200.0],
        },
        index=pd.to_datetime(["2025-01-01", "2025-01-01"]),
    )
    messages = check_quality(dup_df)

    assert any("doublon" in msg.lower() for msg in messages)


def test_check_quality_negative_or_zero_and_too_few_dates():
    bad_df = pd.DataFrame(
        {
            "INDICE": [5000.0],
            "A": [-10.0],
            "B": [0.0],
        },
        index=pd.to_datetime(["2025-01-01"]),
    )
    messages = check_quality(bad_df)

    assert any("trop peu de dates" in msg.lower() for msg in messages)
    assert any("négatives ou nulles" in msg.lower() for msg in messages)
