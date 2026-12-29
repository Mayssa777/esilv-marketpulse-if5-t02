"""Tests de la page Dash, sans reseau, sur un petit tableau ecrit a la main."""

import pandas as pd
import pytest
from dash import dcc, html

from src import config
from src.app import dashboard

LABEL = "Données d'exemple hors ligne"


@pytest.fixture
def prices():
    """Tableau large aligne, au format de docs/DATA_CONTRACT.md."""
    dates = pd.DatetimeIndex(["2025-12-01", "2025-12-02", "2025-12-03"], name="date")
    values = [[200.0, 50.0, 10.0], [210.0, 55.0, 9.0], [220.0, 60.0, 12.0]]
    # Un pivot nomme l'axe des colonnes "ticker" : la legende ne doit pas en dependre.
    columns = pd.Index(config.TICKERS, name="ticker")
    return pd.DataFrame(values, index=dates, columns=columns)


@pytest.fixture
def layout(prices, monkeypatch):
    """Page construite avec une fausse base 100 : le vrai calcul est teste dans l'issue #8."""
    monkeypatch.setattr(dashboard, "base_100", lambda df: 100 * df / df.iloc[0])
    return dashboard.build_layout(prices, LABEL)


def find(layout, component_type):
    """Renvoie le premier composant du type demande."""
    return next(child for child in layout.children if isinstance(child, component_type))


def test_title_names_the_three_series(layout):
    title = find(layout, html.H1).children
    for name in config.NAMES.values():
        assert name in title


def test_info_line_shows_source_period_and_frequency(layout):
    info = find(layout, html.P).children
    assert LABEL in info
    assert "01/12/2025" in info
    assert "03/12/2025" in info
    assert "quotidienne" in info


def test_graph_has_three_named_curves_starting_at_100(layout):
    figure = find(layout, dcc.Graph).figure
    assert [trace.name for trace in figure.data] == list(config.NAMES.values())
    assert [trace.y[0] for trace in figure.data] == [100, 100, 100]


def test_graph_has_axis_titles_and_legend(layout):
    figure = find(layout, dcc.Graph).figure
    assert figure.layout.xaxis.title.text == "Date"
    assert "Base 100" in figure.layout.yaxis.title.text
    assert figure.layout.legend.title.text == "Série"
    assert all(trace.showlegend for trace in figure.data)
