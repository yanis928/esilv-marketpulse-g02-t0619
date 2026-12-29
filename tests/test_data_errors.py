"""Tests des erreurs de données et du mode hors ligne (aucun accès réseau)."""

import pandas as pd
import pytest
import yfinance

from src.config import END, START, TICKERS
from src.data.errors import DataUnavailableError
from src.data.loader import load_prices
from src.data.sample import load_sample


def fake_close(columns):
    """Imite la réponse de yfinance : colonnes à deux niveaux (champ, ticker)."""
    frame = pd.DataFrame(columns, index=pd.DatetimeIndex(["2026-01-05"], name="Date"))
    return pd.concat({"Close": frame}, axis=1)


def test_resultat_vide(monkeypatch):
    monkeypatch.setattr(yfinance, "download", lambda *args, **kwargs: pd.DataFrame())
    with pytest.raises(DataUnavailableError, match="aucune donnée"):
        load_prices(TICKERS, START, END)


@pytest.mark.parametrize(
    "columns",
    [
        {"^IXIC": [20000.0], "MSFT": [400.0]},  # NVDA absente
        {"^IXIC": [20000.0], "MSFT": [400.0], "NVDA": [float("nan")]},  # NVDA vide
    ],
)
def test_serie_manquante(monkeypatch, columns):
    monkeypatch.setattr(yfinance, "download", lambda *args, **kwargs: fake_close(columns))
    with pytest.raises(DataUnavailableError, match="NVDA"):
        load_prices(TICKERS, START, END)


def test_panne_reseau(monkeypatch):
    def panne(*args, **kwargs):
        raise ConnectionError("pas de réseau")

    monkeypatch.setattr(yfinance, "download", panne)
    with pytest.raises(DataUnavailableError, match="échoué"):
        load_prices(TICKERS, START, END)


def test_echantillon(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)  # le chemin ne dépend pas du dossier de lancement
    prices = load_sample()
    assert len(prices) == 20
    assert list(prices.columns) == ["indice", "A", "B"]
    assert prices.index.name == "date"
