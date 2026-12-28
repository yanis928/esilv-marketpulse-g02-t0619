"""Tests du tableau de KPI."""

from pathlib import Path

import pandas as pd
import pytest

from src.analytics.kpi import kpi_table

PRICES_SAMPLE = Path(__file__).parent / "fixtures" / "prices_sample.csv"


def test_exemple_calcule_a_la_main():
    # L'indice gagne 10 %, A gagne 15 % et B perd 5 %.
    prices = pd.DataFrame(
        {"indice": [1000.0, 1100.0], "A": [100.0, 115.0], "B": [200.0, 190.0]},
        index=pd.Index(pd.to_datetime(["2026-01-05", "2026-01-06"]), name="date"),
    )
    kpi = kpi_table(prices)

    assert list(kpi.index) == ["indice", "A", "B"]
    assert list(kpi.columns) == ["premier_prix", "dernier_prix", "performance", "ecart_indice"]
    assert kpi["premier_prix"].tolist() == [1000, 100, 200]
    assert kpi["dernier_prix"].tolist() == [1100, 115, 190]
    assert kpi["performance"].tolist() == pytest.approx([10, 15, -5])
    assert kpi["ecart_indice"].tolist() == pytest.approx([0, 5, -15])


def test_fichier_fictif():
    prices = pd.read_csv(PRICES_SAMPLE, index_col="date", parse_dates=True)
    kpi = kpi_table(prices)

    assert kpi["performance"].tolist() == pytest.approx([4.25, 4.375, 11.467], abs=0.001)
    assert kpi["ecart_indice"].tolist() == pytest.approx([0, 0.125, 7.217], abs=0.001)


def test_tableau_vide():
    empty = pd.DataFrame(columns=["indice", "A", "B"])
    with pytest.raises(ValueError):
        kpi_table(empty)
