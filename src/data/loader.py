"""Téléchargement des prix journaliers depuis Yahoo Finance."""

import pandas as pd
import yfinance


def load_prices(tickers: dict[str, str], start: str, end: str) -> pd.DataFrame:
    """Télécharge les prix de clôture ajustés (date de fin exclue).

    `tickers` associe un nom de colonne à un symbole Yahoo, par exemple {"A": "MSFT"}.
    Les valeurs manquantes sont conservées : elles sont traitées au nettoyage.
    """
    symbols = list(tickers.values())
    # auto_adjust=True : la colonne "Close" tient compte des dividendes et des divisions.
    raw = yfinance.download(symbols, start=start, end=end, auto_adjust=True, progress=False)

    # Yahoo ne garantit pas l'ordre des tickers : on le fixe nous-mêmes.
    prices = raw["Close"][symbols].copy()
    prices.columns = list(tickers.keys())
    prices.index.name = "date"
    return prices.sort_index()
