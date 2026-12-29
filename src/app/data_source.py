"""Chargement des prix pour le dashboard (données réelles ou échantillon)."""

import os

import pandas as pd

from src.config import END, START, TICKERS
from src.data.cleaning import align_prices
from src.data.loader import load_prices
from src.data.sample import load_sample


def get_prices() -> tuple[pd.DataFrame, bool]:
    """Renvoie (prices, is_sample) selon la variable MARKETPULSE_SAMPLE."""
    if os.environ.get("MARKETPULSE_SAMPLE") == "1":
        return load_sample(), True
    raw_prices = load_prices(TICKERS, START, END)
    return align_prices(raw_prices), False
