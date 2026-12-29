"""Normalisation : passage au format large, alignement et contrôle qualité."""

import pandas as pd
from src.config import TICKERS

def to_wide(long_df: pd.DataFrame) -> pd.DataFrame:
    """Passe du format long au format large.

    Entree : DataFrame long (date, ticker, adj_close).
    Sortie : index ``date`` (DatetimeIndex trie, sans doublon), colonnes
    dans l'ordre indice, instrument A, instrument B.
    Issue #7 (Ahmed).
    """
    df = long_df.copy()
    df["date"] = pd.to_datetime(df["date"])

    wide_df = df.pivot_table(
        index="date",
        columns="ticker",
        values="adj_close",
        aggfunc="last",
    )
    wide_df = wide_df.sort_index()
    wide_df.columns.name = None

        return wide_df.reindex(columns=TICKERS)


def align_series(wide_df: pd.DataFrame) -> pd.DataFrame:
    """Garde uniquement les dates ou les trois series existent.

    Entree : DataFrame large, eventuellement avec des valeurs manquantes.
    Sortie : DataFrame large sans aucune valeur manquante, trie par date.
    Issue #7 (Ahmed).
    """
    return wide_df.dropna(how="any").sort_index()


def check_quality(wide_df: pd.DataFrame) -> list[str]:
    """Controle la qualite du DataFrame large et renvoie une liste d'alertes.

    Verifie : serie vide, trop peu de dates, valeurs negatives ou nulles, doublons.
    Issue #7 (Ahmed).
    """
    issues: list[str] = []

    if wide_df.empty:
        issues.append("Série vide : le DataFrame ne contient aucune donnée.")
        return issues

    if wide_df.index.has_duplicates:
        n_dup = int(wide_df.index.duplicated().sum())
        issues.append(f"Doublons détectés : {n_dup} date(s) en double dans l'index.")

    if len(wide_df) < 2:
        issues.append(
            f"Trop peu de dates : {len(wide_df)} date(s) présente(s) (minimum attendu : 2)."
        )

    for col in wide_df.columns:
        series = wide_df[col]
        if series.isna().all():
            issues.append(f"Série vide : la colonne '{col}' ne contient aucune valeur valide.")
        else:
            invalid_count = int((series <= 0).sum())
            if invalid_count > 0:
                issues.append(
                    f"Valeurs négatives ou nulles : {invalid_count} valeur(s) <= 0 "
                    f"dans la colonne '{col}'."
                )

    return issues
