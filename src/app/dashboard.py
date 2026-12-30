"""Dashboard Dash de MarketPulse.

Lancement : ``python -m src.app.dashboard`` (puis scripts/run.sh, issue #12).
"""

import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html
from plotly.graph_objects import Figure

from src.analytics.performance import base_100
from src.config import INDEX, INSTRUMENT_A, INSTRUMENT_B, INTERVAL, NAMES
from src.data import get_prices

# Texte affiche pour chaque frequence Yahoo Finance.
FREQUENCIES = {"1d": "quotidienne", "1wk": "hebdomadaire", "1mo": "mensuelle"}


def build_figure(prices: pd.DataFrame) -> Figure:
    """Trace les trois series en base 100.

    Entree : tableau large aligne (cours ajustes).
    Sortie : figure Plotly, une courbe par serie.
    """
    curves = base_100(prices).rename(columns=NAMES).rename_axis(columns="Série")
    return px.line(curves, labels={"date": "Date", "value": "Base 100 (premier jour = 100)"})


def build_layout(prices: pd.DataFrame, source_label: str) -> html.Div:
    """Construit la page : titre, ligne source/periode/frequence, graphique base 100.

    Entree : tableau large aligne et libelle de la source.
    Sortie : composant Dash racine de la page.
    Issue #10 (Mayssa).
    """
    title = f"MarketPulse : {NAMES[INSTRUMENT_A]} et {NAMES[INSTRUMENT_B]} face au {NAMES[INDEX]}"
    start, end = prices.index[0], prices.index[-1]
    info = (
        f"Source : {source_label} | "
        f"Période : du {start:%d/%m/%Y} au {end:%d/%m/%Y} | "
        f"Fréquence : {FREQUENCIES.get(INTERVAL, INTERVAL)}"
    )
    return html.Div(
        [
            html.H1(title),
            html.P(info),
            dcc.Graph(id="base-100-graph", figure=build_figure(prices)),
        ],
        style={"fontFamily": "sans-serif", "maxWidth": "1100px", "margin": "0 auto"},
    )


def main() -> None:
    """Charge les donnees, construit l'application Dash et lance le serveur.

    Issues #10 et #11 (Mayssa).
    """
    prices, source_label = get_prices()
    app = Dash(__name__, title="MarketPulse")
    app.layout = build_layout(prices, source_label)
    app.run()


if __name__ == "__main__":
    main()
