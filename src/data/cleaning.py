"""Nettoyage des prix et alignement des trois séries sur les mêmes dates."""

import logging

import pandas as pd

logger = logging.getLogger(__name__)


def align_prices(prices: pd.DataFrame) -> pd.DataFrame:
    """Renvoie une copie triée, sans doublon ni prix manquant.

    Aucun trou n'est rempli : un jour incomplet est retiré pour les trois séries.
    """
    # On garde la dernière ligne reçue pour chaque date, avant de trier.
    unique = prices[~prices.index.duplicated(keep="last")]
    aligned = unique.sort_index().dropna()

    logger.info(
        "Alignement : %d doublon(s) et %d date(s) incomplète(s) retirés.",
        len(prices) - len(unique),
        len(unique) - len(aligned),
    )

    if aligned.empty:
        raise ValueError("Aucune date commune : impossible de comparer les trois séries.")

    return aligned
