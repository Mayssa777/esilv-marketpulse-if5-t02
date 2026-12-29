import pandas as pd

from src import config
from src.data.sources import load_sample


def test_columns_and_types():
    df = load_sample(config.SAMPLE_PATH)
    assert list(df.columns) == ["date", "ticker", "adj_close"]
    assert pd.api.types.is_datetime64_any_dtype(df["date"])
    assert pd.api.types.is_float_dtype(df["adj_close"])


def test_three_tickers():
    df = load_sample(config.SAMPLE_PATH)
    assert set(df["ticker"]) == set(config.TICKERS)


def test_sorted_by_ticker_then_date(tmp_path):
    path = tmp_path / "prices.csv"
    path.write_text(
        "date,ticker,adj_close\n2025-12-02,NVDA,2.0\n2025-12-01,NVDA,1.0\n2025-12-02,MSFT,3.0\n"
    )
    df = load_sample(str(path))
    assert list(df["ticker"]) == ["MSFT", "NVDA", "NVDA"]
    assert list(df["adj_close"]) == [3.0, 1.0, 2.0]


def test_one_date_is_missing_for_one_ticker():
    df = load_sample(config.SAMPLE_PATH)
    day = df[df["date"] == "2025-12-10"]
    assert set(day["ticker"]) == {"^IXIC", "MSFT"}
