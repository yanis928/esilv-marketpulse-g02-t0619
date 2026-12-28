"""Tests du filtre de période, sur des prix fictifs (aucun accès réseau)."""

import pandas as pd
import pytest

from src.analytics.period import period_summary, select_period


@pytest.fixture
def prices():
    """Un an de prix fictifs, du lundi au vendredi, du 23/12/2025 au 23/12/2026."""
    dates = pd.bdate_range("2025-12-23", "2026-12-23", name="date")
    days = range(len(dates))
    return pd.DataFrame(
        {
            "indice": [20000.0 + 10 * day for day in days],
            "A": [400.0 + day for day in days],
            "B": [150.0 + 0.5 * day for day in days],
        },
        index=dates,
    )


def test_un_mois(prices):
    result = select_period(prices, 1)
    assert result.index[0] == pd.Timestamp("2026-11-23")
    assert result.index[-1] == pd.Timestamp("2026-12-23")
    assert len(result) == 23
    assert list(result.columns) == ["indice", "A", "B"]


def test_debut_non_cote(prices):
    # 4 mois avant le 23/12/2026 : dimanche 23/08/2026, donc début le lundi 24.
    result = select_period(prices, 4)
    assert result.index[0] == pd.Timestamp("2026-08-24")


def test_periode_plus_longue_que_les_donnees(prices):
    result = select_period(prices, 24)
    pd.testing.assert_frame_equal(result, prices)


def test_tableau_vide(prices):
    empty = prices.iloc[:0]
    with pytest.raises(ValueError, match="vide"):
        select_period(empty, 1)
    with pytest.raises(ValueError, match="vide"):
        period_summary(empty)


@pytest.mark.parametrize("months", [0, -3])
def test_mois_nul_ou_negatif(prices, months):
    with pytest.raises(ValueError, match="supérieur à zéro"):
        select_period(prices, months)


def test_tableau_d_origine_non_modifie(prices):
    original = prices.copy()
    result = select_period(prices, 24)
    result["A"] = 0.0
    pd.testing.assert_frame_equal(prices, original)


def test_resume(prices):
    summary = period_summary(select_period(prices, 1))
    assert summary == {
        "debut": pd.Timestamp("2026-11-23"),
        "fin": pd.Timestamp("2026-12-23"),
        "seances": 23,
    }
