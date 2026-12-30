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


def fake_summary(df, benchmark):
    """Petit tableau au format prevu pour summary_table (issue #9)."""
    performance = 100 * (df.iloc[-1] / df.iloc[0] - 1)
    gap = (performance - performance[benchmark]).drop(benchmark)
    return pd.DataFrame({"Performance (%)": performance, "Écart (%)": gap}).loc[df.columns]


@pytest.fixture(autouse=True)
def fake_functions(monkeypatch):
    """Remplace les fonctions des issues #7 a #9, testees a part."""
    monkeypatch.setattr(dashboard, "base_100", lambda df: 100 * df / df.iloc[0])
    monkeypatch.setattr(dashboard, "summary_table", fake_summary)
    monkeypatch.setattr(dashboard, "check_quality", lambda df: [])


@pytest.fixture
def layout(prices):
    return dashboard.build_layout(prices, LABEL)


@pytest.fixture
def year_prices():
    """Un an de cours qui augmentent chaque jour."""
    dates = pd.date_range("2025-12-01", "2026-11-30", freq="B", name="date")
    values = [[200.0 + i, 50.0 + i, 10.0 + i] for i in range(len(dates))]
    return pd.DataFrame(values, index=dates, columns=config.TICKERS)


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


@pytest.mark.parametrize(
    ("months", "first_day"),
    [(1, "2026-10-30"), (3, "2026-08-31"), (6, "2026-06-01"), (12, "2025-12-01")],
)
def test_period_keeps_the_last_months(year_prices, months, first_day):
    window = dashboard.select_period(year_prices, months)
    assert window.index[0] == pd.Timestamp(first_day)
    assert window.index[-1] == year_prices.index[-1]


def test_base_100_restarts_when_period_changes(year_prices):
    _, figure, _ = dashboard.build_content(year_prices, LABEL, 1)
    assert [trace.y[0] for trace in figure.data] == [100, 100, 100]


def test_table_shows_one_row_per_series(prices):
    table = dashboard.build_table(prices)
    rows = [[cell.children for cell in row.children] for row in table.children[1].children]
    assert rows == [
        ["NASDAQ Composite", "10.00", "-"],
        ["Microsoft", "20.00", "10.00"],
        ["NVIDIA", "20.00", "10.00"],
    ]


def test_daily_return_has_three_decimals():
    assert dashboard.format_value(0.0234, "Rendement journalier moyen (%)") == "0.023"
    assert dashboard.format_value(12.346, "Performance cumulée (%)") == "12.35"
    assert dashboard.format_value(float("nan"), "Écart face à l'indice (%)") == "-"


def test_messages_for_sample_data_and_quality(prices, monkeypatch):
    monkeypatch.setattr(dashboard, "check_quality", lambda df: ["Trop peu de dates"])
    texts = [message.children for message in dashboard.build_messages(prices, LABEL)]
    assert len(texts) == 2
    assert "fictives" in texts[0]
    assert texts[1] == "Trop peu de dates"


def test_no_message_when_data_is_fine(prices):
    assert dashboard.build_messages(prices, "Yahoo Finance") == []


def test_page_without_data_shows_a_message():
    layout = dashboard.create_app(pd.DataFrame(), "aucune").layout
    assert "Aucune donnée disponible" in find(layout, html.P).children


def test_load_prices_returns_empty_table_on_error(monkeypatch):
    def broken_source(source):
        raise ValueError("Yahoo ne répond pas")

    monkeypatch.setattr(dashboard, "get_prices", broken_source)
    prices, _ = dashboard.load_prices("yahoo")
    assert prices.empty


@pytest.mark.parametrize(("options", "source"), [([], "yahoo"), (["--sample"], "sample")])
def test_sample_option_chooses_the_source(prices, monkeypatch, options, source):
    calls = []

    def fake_get_prices(name):
        calls.append(name)
        return prices, LABEL

    monkeypatch.setattr(dashboard, "get_prices", fake_get_prices)
    monkeypatch.setattr(dashboard.Dash, "run", lambda app: None)
    monkeypatch.setattr("sys.argv", ["dashboard", *options])
    dashboard.main()
    assert calls == [source]
