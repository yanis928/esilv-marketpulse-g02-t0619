"""Tests de la source de données et de la gestion d'erreur du dashboard."""

import pandas as pd
import pytest

from src.app import data_source, main
from src.data.errors import DataUnavailableError


def _make_sample_df() -> pd.DataFrame:
    dates = pd.bdate_range("2026-01-05", periods=5, name="date")
    return pd.DataFrame(
        {
            "indice": [100.0, 101.0, 102.0, 103.0, 104.0],
            "A": [50.0, 51.0, 52.0, 53.0, 54.0],
            "B": [200.0, 202.0, 204.0, 206.0, 208.0],
        },
        index=dates,
    )


def test_get_prices_mode_echantillon(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("MARKETPULSE_SAMPLE", "1")
    fake_df = _make_sample_df()
    monkeypatch.setattr(data_source, "load_sample", lambda: fake_df)

    prices, is_sample = data_source.get_prices()

    assert is_sample is True
    assert prices.equals(fake_df)


def test_get_prices_mode_reel(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.delenv("MARKETPULSE_SAMPLE", raising=False)
    fake_df = _make_sample_df()
    calls: dict[str, bool] = {"load": False, "align": False}

    def fake_load(tickers, start, end):
        calls["load"] = True
        return fake_df

    def fake_align(df):
        calls["align"] = True
        return df

    monkeypatch.setattr(data_source, "load_prices", fake_load)
    monkeypatch.setattr(data_source, "align_prices", fake_align)

    prices, is_sample = data_source.get_prices()

    assert is_sample is False
    assert calls["load"] is True
    assert calls["align"] is True
    assert prices.equals(fake_df)


def test_build_app_affiche_erreur(monkeypatch: pytest.MonkeyPatch):
    def fake_get_prices():
        raise DataUnavailableError("Série Microsoft (MSFT) indisponible.")

    monkeypatch.setattr(main, "get_prices", fake_get_prices)
    app = main.build_app()
    text = str(app.layout)

    assert "Série Microsoft (MSFT) indisponible." in text
    assert "Données fictives de test" not in text
