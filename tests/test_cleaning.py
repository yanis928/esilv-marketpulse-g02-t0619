"""Tests de l'alignement des dates (aucun accès réseau)."""

import logging

import pandas as pd
import pytest

from src.data.cleaning import align_prices


def make_prices(dates, a=None):
    """Petit tableau de prix au format commun ; `a` permet de choisir la colonne A."""
    n = len(dates)
    return pd.DataFrame(
        {"indice": [1000.0] * n, "A": a or [50.0] * n, "B": [200.0] * n},
        index=pd.Index(pd.to_datetime(dates), name="date"),
    )


def test_series_deja_alignees():
    prices = make_prices(["2026-01-05", "2026-01-06"])
    pd.testing.assert_frame_equal(align_prices(prices), prices)


def test_dates_decalees():
    index_ = pd.Series([1000.0, 1010.0], index=pd.to_datetime(["2026-01-05", "2026-01-06"]))
    action = pd.Series([50.0, 51.0], index=pd.to_datetime(["2026-01-06", "2026-01-07"]))
    prices = pd.DataFrame({"indice": index_, "A": action, "B": action})

    assert list(align_prices(prices).index) == [pd.Timestamp("2026-01-06")]


def test_valeur_manquante_non_remplie():
    prices = make_prices(["2026-01-05", "2026-01-06", "2026-01-07"], a=[50.0, None, 52.0])
    result = align_prices(prices)
    assert result["A"].tolist() == [50.0, 52.0]


def test_doublon_garde_la_derniere_valeur():
    prices = make_prices(["2026-01-05", "2026-01-05"], a=[50.0, 55.0])
    assert align_prices(prices)["A"].tolist() == [55.0]


def test_dates_en_desordre():
    prices = make_prices(["2026-01-07", "2026-01-05", "2026-01-06"])
    assert align_prices(prices).index.is_monotonic_increasing


def test_aucune_date_commune():
    prices = make_prices(["2026-01-05"], a=[float("nan")])
    with pytest.raises(ValueError, match="Aucune date commune"):
        align_prices(prices)


def test_tableau_origine_non_modifie():
    prices = make_prices(["2026-01-06", "2026-01-05"], a=[50.0, None])
    original = prices.copy()
    align_prices(prices)
    pd.testing.assert_frame_equal(prices, original)


def test_nombre_de_dates_retirees_dans_les_logs(caplog):
    prices = make_prices(["2026-01-05", "2026-01-05", "2026-01-06"], a=[50.0, 50.0, None])
    with caplog.at_level(logging.INFO):
        align_prices(prices)
    assert "1 doublon(s) et 1 date(s) incomplète(s)" in caplog.text
