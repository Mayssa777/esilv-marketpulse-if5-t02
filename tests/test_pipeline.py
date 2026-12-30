from src.analytics.performance import base_100, summary_table
from src.config import SAMPLE_PATH, TICKERS
from src.data.prepare import align_series, to_wide
from src.data.sources import load_sample


def test_pipeline_offline():
    """Teste toute la chaîne de traitement sans accès réseau."""

    # Chargement des données d'exemple
    long_df = load_sample(SAMPLE_PATH)
    assert not long_df.empty

    # Passage au format large
    wide_df = to_wide(long_df)

    # Alignement des séries sur les dates communes
    aligned_df = align_series(wide_df)

    assert not aligned_df.empty
    assert aligned_df.shape[1] == 3
    assert list(aligned_df.columns) == TICKERS
    assert not aligned_df.isna().any().any()
    assert aligned_df.index.equals(wide_df.dropna().index)

    # Vérification de la base 100
    normalized = base_100(aligned_df)

    assert normalized.shape == aligned_df.shape
    assert (normalized.iloc[0] == 100.0).all()
    assert not normalized.isna().any().any()

    # Vérification du tableau des indicateurs
    table = summary_table(aligned_df, "^IXIC")

    assert not table.empty
    assert list(table.index) == TICKERS
    assert list(table.columns) == [
        "Performance cumulée (%)",
        "Rendement journalier moyen (%)",
        "Écart face à l'indice (%)",
    ]
