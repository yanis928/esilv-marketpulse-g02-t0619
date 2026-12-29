"""Téléchargement des prix journaliers depuis Yahoo Finance."""

import pandas as pd
import yfinance

from src.data.errors import DataUnavailableError


def load_prices(tickers: dict[str, str], start: str, end: str) -> pd.DataFrame:
    """Télécharge les prix de clôture ajustés (date de fin exclue).

    `tickers` associe un nom de colonne à un symbole Yahoo, par exemple {"A": "MSFT"}.
    Les valeurs manquantes sont conservées : elles sont traitées au nettoyage.
    Lève DataUnavailableError si une série ne peut pas être obtenue.
    """
    symbols = list(tickers.values())
    names = ", ".join(f"{name} ({symbol})" for name, symbol in tickers.items())

    try:
        # auto_adjust=True : la colonne "Close" tient compte des dividendes et des divisions.
        raw = yfinance.download(symbols, start=start, end=end, auto_adjust=True, progress=False)
    except Exception as error:  # yfinance peut lever des erreurs très variées
        raise DataUnavailableError(f"Le téléchargement a échoué pour : {names}.") from error

    if raw is None or raw.empty:
        raise DataUnavailableError(f"Yahoo Finance n'a renvoyé aucune donnée pour : {names}.")

    # Souvent, yfinance ne lève pas d'erreur : la série est seulement absente ou vide.
    close = raw["Close"]
    for name, symbol in tickers.items():
        if symbol not in close.columns or close[symbol].isna().all():
            raise DataUnavailableError(f"Aucun prix disponible pour la série {name} ({symbol}).")

    # Yahoo ne garantit pas l'ordre des tickers : on le fixe nous-mêmes.
    prices = close[symbols].copy()
    prices.columns = list(tickers.keys())
    prices.index.name = "date"
    return prices.sort_index()
