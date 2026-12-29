from datetime import date

import pandas as pd
import pytest

import src.data
from src import config
from src.data.sources import YahooError, fetch_yahoo, load_sample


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


def fake_yahoo_table(tickers):
    """Imite le tableau de yfinance : une colonne (champ, ticker) par serie."""
    columns = pd.MultiIndex.from_product([["Adj Close"], tickers], names=["Price", "Ticker"])
    days = pd.DatetimeIndex(["2025-12-01", "2025-12-02"], name="Date")
    return pd.DataFrame([[10.0] * len(tickers), [11.0] * len(tickers)], index=days, columns=columns)


def replace_download(monkeypatch, table):
    """Remplace yfinance.download par une fausse fonction, et note ses arguments."""
    calls = {}

    def fake_download(tickers, **options):
        calls.update(options)
        return table

    monkeypatch.setattr("src.data.sources.yf.download", fake_download)
    return calls


def fetch_december_first_and_second():
    return fetch_yahoo(config.TICKERS, date(2025, 12, 1), date(2025, 12, 2))


def test_fetch_yahoo_returns_long_format(monkeypatch):
    calls = replace_download(monkeypatch, fake_yahoo_table(config.TICKERS))
    df = fetch_december_first_and_second()
    assert list(df.columns) == ["date", "ticker", "adj_close"]
    assert len(df) == 6
    assert set(df["ticker"]) == set(config.TICKERS)
    assert calls["auto_adjust"] is False
    assert calls["end"] == date(2025, 12, 3)


def test_fetch_yahoo_empty_table(monkeypatch):
    replace_download(monkeypatch, pd.DataFrame())
    with pytest.raises(YahooError, match="vide"):
        fetch_december_first_and_second()


def test_fetch_yahoo_unknown_ticker(monkeypatch):
    table = fake_yahoo_table(config.TICKERS)
    table[("Adj Close", "NVDA")] = float("nan")
    replace_download(monkeypatch, table)
    with pytest.raises(YahooError, match="NVDA"):
        fetch_december_first_and_second()


def test_get_prices_from_yahoo(monkeypatch):
    replace_download(monkeypatch, fake_yahoo_table(config.TICKERS))
    df, label = src.data.get_prices("yahoo")
    assert label == "Yahoo Finance"
    assert list(df.columns) == config.TICKERS
    assert len(df) == 2


def test_get_prices_falls_back_to_sample(monkeypatch):
    def broken_yahoo(tickers, start, end):
        raise YahooError("panne simulee")

    monkeypatch.setattr(src.data, "fetch_yahoo", broken_yahoo)
    df, label = src.data.get_prices("yahoo")
    assert label == "Données d'exemple hors ligne"
    assert list(df.columns) == config.TICKERS
    assert not df.isna().any().any()


def test_get_prices_unknown_source():
    with pytest.raises(ValueError, match="bloomberg"):
        src.data.get_prices("bloomberg")
