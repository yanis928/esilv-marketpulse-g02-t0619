"""Filtre de période : garder les derniers mois d'un tableau de prix."""

import pandas as pd


def select_period(prices: pd.DataFrame, months: int) -> pd.DataFrame:
    """Renvoie une copie des derniers mois du tableau, à partir de sa dernière date.

    Si le début calculé n'est pas coté, la période commence à la première séance suivante.
    Si la période dépasse les données, tout le tableau est renvoyé.
    """
    if prices.empty:
        raise ValueError("Le tableau de prix est vide : impossible de choisir une période.")
    if months <= 0:
        raise ValueError(f"Le nombre de mois doit être supérieur à zéro (reçu : {months}).")

    start = prices.index[-1] - pd.DateOffset(months=months)
    return prices.loc[prices.index >= start].copy()


def period_summary(prices: pd.DataFrame) -> dict:
    """Renvoie la première date, la dernière date et le nombre de séances du tableau."""
    if prices.empty:
        raise ValueError("Le tableau de prix est vide : impossible de résumer la période.")

    return {"debut": prices.index[0], "fin": prices.index[-1], "seances": len(prices)}
