"""Tests des interactions du dashboard (période, base 100 et KPI)."""

import pandas as pd
import pytest

from src.app.main import create_app, update_view


@pytest.fixture
def year_prices() -> pd.DataFrame:
    """Tableau fictif d'un an (du lundi au vendredi)."""
    dates = pd.bdate_range("2025-12-23", "2026-12-23", name="date")
    days = range(len(dates))
    return pd.DataFrame(
        {
            "indice": [1000.0 + day for day in days],
            "A": [100.0 + 0.5 * day for day in days],
            "B": [200.0 + 0.2 * day for day in days],
        },
        index=dates,
    )


def test_update_view_1_mois(year_prices: pd.DataFrame):
    base100, kpi, summary = update_view(year_prices, 1)

    assert len(base100) < len(year_prices)
    assert base100.iloc[0].tolist() == pytest.approx([100.0, 100.0, 100.0])
    assert list(kpi.index) == ["indice", "A", "B"]
    assert list(kpi.columns) == ["premier_prix", "dernier_prix", "performance", "ecart_indice"]
    assert summary["seances"] == len(base100)
    assert summary["debut"] == base100.index[0]
    assert summary["fin"] == base100.index[-1]


def test_update_view_12_mois(year_prices: pd.DataFrame):
    base100, kpi, summary = update_view(year_prices, 12)

    assert len(base100) == len(year_prices)
    assert base100.iloc[0].tolist() == pytest.approx([100.0, 100.0, 100.0])
    assert kpi.loc["indice", "ecart_indice"] == pytest.approx(0.0)
    assert summary["seances"] == len(year_prices)


def test_create_app_avec_interactions(year_prices: pd.DataFrame):
    app = create_app(year_prices)
    assert app.layout is not None
