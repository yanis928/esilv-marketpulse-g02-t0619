"""Tests du téléchargement, avec un faux Yahoo Finance (aucun accès réseau)."""

import pandas as pd
import pytest
import yfinance

from src.config import END, START, TICKERS
from src.data.loader import load_prices


@pytest.fixture
def appels(monkeypatch):
    """Remplace yfinance.download et garde la trace des paramètres reçus."""
    recus = {}

    def faux_download(tickers, **options):
        recus["tickers"] = tickers
        recus.update(options)
        # Comme le vrai : colonnes à deux niveaux (champ, ticker), ici dans le désordre.
        colonnes = pd.MultiIndex.from_product(
            [["Close", "Volume"], ["MSFT", "NVDA", "^IXIC"]], names=["Price", "Ticker"]
        )
        dates = pd.DatetimeIndex(["2026-01-06", "2026-01-05"], name="Date")
        valeurs = [
            [402.0, 152.0, 20110.0, 1, 1, 1],
            [400.0, None, 20000.0, 1, 1, 1],
        ]
        return pd.DataFrame(valeurs, index=dates, columns=colonnes)

    monkeypatch.setattr(yfinance, "download", faux_download)
    return recus


def test_colonnes_dans_le_bon_ordre(appels):
    prices = load_prices(TICKERS, START, END)
    assert list(prices.columns) == ["indice", "A", "B"]
    assert prices.iloc[-1].tolist() == [20110.0, 402.0, 152.0]


def test_index_de_dates_trie(appels):
    prices = load_prices(TICKERS, START, END)
    assert prices.index.name == "date"
    assert prices.index.is_monotonic_increasing


def test_valeur_manquante_conservee(appels):
    prices = load_prices(TICKERS, START, END)
    assert len(prices) == 2
    assert pd.isna(prices.iloc[0]["B"])


def test_parametres_envoyes(appels):
    load_prices(TICKERS, START, END)
    assert appels["tickers"] == ["^IXIC", "MSFT", "NVDA"]
    assert appels["start"] == START
    assert appels["end"] == END
    assert appels["auto_adjust"] is True
