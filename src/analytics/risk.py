"""Indicateurs de risque : volatilité, drawdown maximal et corrélation."""

import pandas as pd

from src.analytics.performance import daily_returns

TRADING_DAYS = 252  # nombre de jours de bourse dans une année (hypothèse)
MIN_PRICES = 3  # il faut 3 prix pour avoir 2 rendements, donc un écart-type


def check_prices(prices: pd.DataFrame) -> None:
    """Lève une erreur si le tableau est vide ou trop court."""
    if len(prices) < MIN_PRICES:
        raise ValueError(f"Il faut au moins {MIN_PRICES} jours de prix pour mesurer le risque.")


def annualized_volatility(prices: pd.DataFrame) -> pd.Series:
    """Renvoie la volatilité annualisée de chaque série (0.20 veut dire 20 %)."""
    check_prices(prices)
    return daily_returns(prices).std() * TRADING_DAYS**0.5


def max_drawdown(prices: pd.DataFrame) -> pd.Series:
    """Renvoie la plus forte baisse depuis un sommet précédent (-0.20 veut dire -20 %)."""
    check_prices(prices)
    # cummax donne, pour chaque jour, le plus haut prix atteint jusque-là.
    drawdown = prices / prices.cummax() - 1
    return drawdown.min()


def correlation_matrix(prices: pd.DataFrame) -> pd.DataFrame:
    """Renvoie la corrélation entre les rendements journaliers des séries."""
    check_prices(prices)
    return daily_returns(prices).corr()
