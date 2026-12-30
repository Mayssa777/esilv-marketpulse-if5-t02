"""Dashboard Dash de MarketPulse.

Lancement : ``./scripts/run.sh``, avec ``--sample`` pour les donnees d'exemple.
"""

import argparse

import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, dcc, html
from plotly.graph_objects import Figure

from src.analytics.performance import base_100, summary_table
from src.config import INDEX, INSTRUMENT_A, INSTRUMENT_B, INTERVAL, NAMES
from src.data import get_prices
from src.data.prepare import check_quality

# Texte affiche pour chaque frequence Yahoo Finance.
FREQUENCIES = {"1d": "quotidienne", "1wk": "hebdomadaire", "1mo": "mensuelle"}

# Periodes proposees : nombre de mois -> texte affiche.
PERIODS = {1: "1 mois", 3: "3 mois", 6: "6 mois", 12: "1 an"}
DEFAULT_PERIOD = 12

TITLE = f"MarketPulse : {NAMES[INSTRUMENT_A]} et {NAMES[INSTRUMENT_B]} face au {NAMES[INDEX]}"
PAGE_STYLE = {"fontFamily": "sans-serif", "maxWidth": "1100px", "margin": "0 auto"}
CELL_STYLE = {"border": "1px solid #ccc", "padding": "6px 12px"}


def select_period(prices: pd.DataFrame, months: int) -> pd.DataFrame:
    """Garde les derniers mois du tableau, a partir de la derniere date connue."""
    start = prices.index[-1] - pd.DateOffset(months=months)
    return prices.loc[start:]


def build_figure(prices: pd.DataFrame) -> Figure:
    """Trace les trois series en base 100.

    Entree : tableau large aligne (cours ajustes).
    Sortie : figure Plotly, une courbe par serie.
    """
    curves = base_100(prices).rename(columns=NAMES).rename_axis(columns="Série")
    return px.line(curves, labels={"date": "Date", "value": "Base 100 (premier jour = 100)"})


def build_table(prices: pd.DataFrame) -> html.Table:
    """Affiche le resultat de summary_table, une ligne par serie."""
    summary = summary_table(prices, INDEX).rename(index=NAMES)
    header = html.Tr([html.Th(text, style=CELL_STYLE) for text in ["Série", *summary.columns]])
    rows = []
    for name, values in summary.iterrows():
        texts = [name, *(format_value(value, column) for column, value in values.items())]
        rows.append(html.Tr([html.Td(text, style=CELL_STYLE) for text in texts]))
    return html.Table([html.Thead(header), html.Tbody(rows)], style={"borderCollapse": "collapse"})


def format_value(value: float, column: str) -> str:
    """Deux decimales, trois pour le rendement journalier, un tiret si la valeur est vide."""
    if pd.isna(value):
        return "-"
    decimals = 3 if "journalier" in column else 2
    return f"{value:.{decimals}f}"


def build_info(prices: pd.DataFrame, source_label: str) -> str:
    """Ligne source, periode affichee et frequence."""
    start, end = prices.index[0], prices.index[-1]
    return (
        f"Source : {source_label} | "
        f"Période : du {start:%d/%m/%Y} au {end:%d/%m/%Y} | "
        f"Fréquence : {FREQUENCIES.get(INTERVAL, INTERVAL)}"
    )


def build_content(
    prices: pd.DataFrame, source_label: str, months: int
) -> tuple[str, Figure, html.Table]:
    """Construit les trois parties de la page qui dependent de la periode."""
    window = select_period(prices, months)
    return build_info(window, source_label), build_figure(window), build_table(window)


def build_messages(prices: pd.DataFrame, source_label: str) -> list[html.P]:
    """Messages pour l'utilisateur : donnees d'exemple et problemes de qualite."""
    messages = check_quality(prices)
    if "exemple" in source_label:
        messages = ["Données fictives : ce ne sont pas des cours réels.", *messages]
    return [html.P(text, style={"color": "#b00020"}) for text in messages]


def build_layout(prices: pd.DataFrame, source_label: str) -> html.Div:
    """Construit la page complete, ou un simple message si le tableau est vide.

    Entree : tableau large aligne et libelle de la source.
    Sortie : composant Dash racine de la page.
    Issues #10 et #11 (Mayssa).
    """
    if prices.empty:
        message = "Aucune donnée disponible. Vérifiez la connexion puis relancez l'application."
        return html.Div([html.H1(TITLE), html.P(message)], style=PAGE_STYLE)

    info, figure, table = build_content(prices, source_label, DEFAULT_PERIOD)
    return html.Div(
        [
            html.H1(TITLE),
            html.P(info, id="info"),
            html.Div(build_messages(prices, source_label), id="messages"),
            dcc.RadioItems(
                id="period",
                options=[{"label": text, "value": months} for months, text in PERIODS.items()],
                value=DEFAULT_PERIOD,
                inline=True,
            ),
            dcc.Graph(id="base-100-graph", figure=figure),
            html.Div(table, id="summary"),
        ],
        style=PAGE_STYLE,
    )


def create_app(prices: pd.DataFrame, source_label: str) -> Dash:
    """Cree l'application et relie le choix de la periode au reste de la page."""
    app = Dash(__name__, title="MarketPulse")
    app.layout = build_layout(prices, source_label)
    if prices.empty:
        return app

    @app.callback(
        Output("info", "children"),
        Output("base-100-graph", "figure"),
        Output("summary", "children"),
        Input("period", "value"),
        prevent_initial_call=True,
    )
    def update_period(months):
        return build_content(prices, source_label, months)

    return app


def load_prices(source: str) -> tuple[pd.DataFrame, str]:
    """Charge les cours ; renvoie un tableau vide si aucune source ne repond."""
    try:
        return get_prices(source)
    except (OSError, ValueError) as error:
        print(f"Chargement impossible : {error}")
        return pd.DataFrame(), "aucune"


def main() -> None:
    """Charge les donnees, cree l'application et lance le serveur."""
    parser = argparse.ArgumentParser(description="Dashboard MarketPulse")
    parser.add_argument("--sample", action="store_true", help="utiliser les données d'exemple")
    args = parser.parse_args()

    prices, source_label = load_prices("sample" if args.sample else "yahoo")
    create_app(prices, source_label).run()


if __name__ == "__main__":
    main()
