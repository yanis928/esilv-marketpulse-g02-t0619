"""Tests des rendements, de la performance et de la base 100."""

import pandas as pd
import pytest

from src.analytics.performance import cumulative_performance, daily_returns, to_base100


def make_prices():
    """Petit tableau de prix : la colonne A est calculée à la main."""
    dates = pd.to_datetime(["2026-01-05", "2026-01-06", "2026-01-07"])
    return pd.DataFrame(
        {
            "indice": [1000.0, 1010.0, 1020.0],
            "A": [50.0, 55.0, 44.0],
            "B": [200.0, 190.0, 210.0],
        },
        index=pd.Index(dates, name="date"),
    )


def test_rendements_journaliers():
    returns = daily_returns(make_prices())
    assert len(returns) == 2  # 3 prix donnent 2 rendements
    assert returns["A"].tolist() == pytest.approx([0.10, -0.20])


def test_performance():
    performance = cumulative_performance(make_prices())
    assert performance["A"] == pytest.approx(-0.12)


def test_base_100():
    base100 = to_base100(make_prices())
    assert base100["A"].tolist() == pytest.approx([100, 110, 88])


def test_les_trois_series_partent_de_100():
    base100 = to_base100(make_prices())
    assert list(base100.columns) == ["indice", "A", "B"]
    assert base100.iloc[0].tolist() == pytest.approx([100, 100, 100])


def test_tableau_vide():
    empty = pd.DataFrame(columns=["indice", "A", "B"])
    with pytest.raises(ValueError):
        daily_returns(empty)
    with pytest.raises(ValueError):
        cumulative_performance(empty)
    with pytest.raises(ValueError):
        to_base100(empty)


def test_tableau_origine_non_modifie():
    prices = make_prices()
    daily_returns(prices)
    cumulative_performance(prices)
    to_base100(prices)
    pd.testing.assert_frame_equal(prices, make_prices())
