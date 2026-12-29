"""Acquisition des donnees : Yahoo Finance et fichier d'exemple hors ligne.

Les deux fonctions renvoient un tableau au format LONG (voir docs/DATA_CONTRACT.md) :
colonnes ``date``, ``ticker``, ``adj_close``.
"""

from datetime import date, timedelta

import pandas as pd
import yfinance as yf
from yfinance.exceptions import YFException


class YahooError(Exception):
    """Yahoo Finance n'a pas renvoye de donnees utilisables."""


def load_sample(path: str) -> pd.DataFrame:
    """Lit le fichier d'exemple hors ligne.

    Entree : chemin d'un CSV au format long (date, ticker, adj_close).
    Sortie : DataFrame long, ``date`` en type date, trie par ticker puis par date.
    Issue #5 (Mael).
    """
    df = pd.read_csv(path, parse_dates=["date"])
    df = df[["date", "ticker", "adj_close"]]
    return df.sort_values(["ticker", "date"]).reset_index(drop=True)


def fetch_yahoo(tickers: list[str], start: date, end: date) -> pd.DataFrame:
    """Telecharge les clotures ajustees depuis Yahoo Finance.

    Entree : liste de tickers Yahoo, date de debut, date de fin.
    Sortie : DataFrame long (date, ticker, adj_close).
    Doit lever une erreur claire si Yahoo renvoie un tableau vide ou un ticker inconnu.
    Ne jamais appeler cette fonction dans les tests.
    Issue #6 (Mael).
    """
    try:
        # yfinance exclut la date de fin : on ajoute un jour pour la garder.
        data = yf.download(
            tickers,
            start=start,
            end=end + timedelta(days=1),
            auto_adjust=False,
            progress=False,
        )
    except (YFException, OSError) as error:
        raise YahooError(f"Yahoo Finance ne repond pas : {error}") from error

    if data is None or data.empty:
        raise YahooError("Yahoo Finance a renvoye un tableau vide.")

    prices = data["Adj Close"].dropna(axis="columns", how="all")
    missing = [ticker for ticker in tickers if ticker not in prices.columns]
    if missing:
        raise YahooError(f"Aucune donnee Yahoo Finance pour : {', '.join(missing)}")

    long_df = prices.rename_axis("date").reset_index()
    long_df = long_df.melt(id_vars="date", var_name="ticker", value_name="adj_close").dropna()
    return long_df.sort_values(["ticker", "date"]).reset_index(drop=True)
