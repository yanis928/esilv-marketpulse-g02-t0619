"""Tableau de KPI : prix, performance et écart avec l'indice."""

import pandas as pd

from src.analytics.performance import cumulative_performance


def kpi_table(prices: pd.DataFrame) -> pd.DataFrame:
    """Renvoie une ligne par série avec ses prix, sa performance et son écart avec l'indice.

    La performance est en % (15.0 veut dire 15 %) et l'écart est en points de pourcentage.
    """
    if prices.empty:
        raise ValueError("Le tableau de prix est vide : impossible de calculer les KPI.")

    performance = cumulative_performance(prices) * 100

    return pd.DataFrame(
        {
            "premier_prix": prices.iloc[0],
            "dernier_prix": prices.iloc[-1],
            "performance": performance,
            "ecart_indice": performance - performance["indice"],
        }
    )
