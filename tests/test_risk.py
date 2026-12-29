"""Tests des indicateurs de risque."""

import pandas as pd
import pytest

from src.analytics.risk import annualized_volatility, correlation_matrix, max_drawdown


def make_prices():
    """Rendements de A et B : +10 % puis -20 %. L'indice fait l'inverse : -10 % puis +20 %."""
    dates = pd.to_datetime(["2026-01-05", "2026-01-06", "2026-01-07"])
    return pd.DataFrame(
        {
            "indice": [100.0, 90.0, 108.0],
            "A": [50.0, 55.0, 44.0],
            "B": [100.0, 110.0, 88.0],
        },
        index=pd.Index(dates, name="date"),
    )


def test_volatilite_annualisee():
    # Moyenne de 0.10 et -0.20 : -0.05, donc deux écarts de 0.15.
    # Variance : (0.15² + 0.15²) / (2 - 1) = 0.045, puis on annualise avec 252 jours.
    volatility = annualized_volatility(make_prices())
    assert volatility["A"] == pytest.approx((0.045 * 252) ** 0.5)


def test_drawdown_maximal():
    drawdown = max_drawdown(make_prices())
    assert drawdown["A"] == pytest.approx(-0.20)  # de 55 à 44
    assert drawdown["indice"] == pytest.approx(-0.10)  # de 100 à 90


def test_drawdown_nul_si_les_prix_montent():
    prices = pd.DataFrame({"A": [10.0, 11.0, 12.0]})
    assert max_drawdown(prices)["A"] == 0


def test_correlation():
    correlation = correlation_matrix(make_prices())
    assert correlation.loc["A", "A"] == pytest.approx(1)
    assert correlation.loc["A", "B"] == pytest.approx(1)  # mêmes rendements
    assert correlation.loc["A", "indice"] == pytest.approx(-1)  # rendements opposés


@pytest.mark.parametrize("function", [annualized_volatility, max_drawdown, correlation_matrix])
def test_tableau_vide_ou_trop_court(function):
    with pytest.raises(ValueError):
        function(make_prices().iloc[:0])
    with pytest.raises(ValueError):
        function(make_prices().iloc[:2])
