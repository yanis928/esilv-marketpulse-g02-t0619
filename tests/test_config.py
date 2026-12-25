"""Tests de la configuration et du fichier de prix fictifs (aucun accès réseau)."""

from datetime import date
from pathlib import Path

import pandas as pd

from src.config import END, START, TICKERS

PRICES_SAMPLE = Path(__file__).parent / "fixtures" / "prices_sample.csv"


def test_trois_tickers():
    assert len(TICKERS) == 3


def test_aucun_ticker_aapl():
    assert "AAPL" not in TICKERS.values()


def test_start_avant_end():
    assert date.fromisoformat(START) < date.fromisoformat(END)


def test_colonnes_du_csv():
    prices = pd.read_csv(PRICES_SAMPLE)
    assert list(prices.columns) == ["date", "indice", "A", "B"]


def test_csv_vingt_jours_ouvres():
    prices = pd.read_csv(PRICES_SAMPLE, parse_dates=["date"])
    assert len(prices) == 20
    assert (prices["date"].dt.day_of_week < 5).all()  # 0 = lundi, 4 = vendredi
