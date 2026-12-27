"""Calculs de base : rendements journaliers, performance et base 100."""

import pandas as pd


def daily_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Renvoie le rendement simple de chaque jour (0.10 veut dire 10 %)."""
    if prices.empty:
        raise ValueError("Le tableau de prix est vide : impossible de calculer les rendements.")

    returns = prices / prices.shift(1) - 1
    # Le premier jour n'a pas de veille, donc pas de rendement : on le retire.
    return returns.iloc[1:]


def cumulative_performance(prices: pd.DataFrame) -> pd.Series:
    """Renvoie la performance de chaque série sur toute la période (-0.12 veut dire -12 %)."""
    if prices.empty:
        raise ValueError("Le tableau de prix est vide : impossible de calculer la performance.")

    return prices.iloc[-1] / prices.iloc[0] - 1


def to_base100(prices: pd.DataFrame) -> pd.DataFrame:
    """Ramène chaque série à 100 au premier jour."""
    if prices.empty:
        raise ValueError("Le tableau de prix est vide : impossible de calculer la base 100.")

    return prices / prices.iloc[0] * 100
