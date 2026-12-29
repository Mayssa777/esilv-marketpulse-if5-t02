"""Point d'entree unique de la couche donnees."""

import pandas as pd

from src import config
from src.data.prepare import align_series, to_wide
from src.data.sources import YahooError, fetch_yahoo, load_sample

YAHOO_LABEL = "Yahoo Finance"
SAMPLE_LABEL = "Données d'exemple hors ligne"


def get_prices(source: str = "yahoo") -> tuple[pd.DataFrame, str]:
    """Renvoie les trois series alignees et le libelle de leur source.

    Entree : ``"yahoo"`` ou ``"sample"``.
    Sortie : (DataFrame large aligne, libelle). Le libelle vaut ``"Yahoo Finance"`` ou
    ``"Données d'exemple hors ligne"`` ; le dashboard l'affiche tel quel.
    Si Yahoo echoue, repli automatique sur les donnees d'exemple.
    Issue #6 (Mael).
    """
    if source not in ("yahoo", "sample"):
        raise ValueError(f"Source inconnue : {source}")

    label = SAMPLE_LABEL
    if source == "yahoo":
        try:
            long_df = fetch_yahoo(config.TICKERS, config.START, config.END)
            label = YAHOO_LABEL
        except YahooError:
            long_df = load_sample(config.SAMPLE_PATH)
    else:
        long_df = load_sample(config.SAMPLE_PATH)

    return align_series(to_wide(long_df)), label
