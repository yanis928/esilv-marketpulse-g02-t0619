"""Tests de la phrase du titre et de la position des noms de courbe."""

import pandas as pd
import pytest

from src.analytics.kpi import kpi_table
from src.analytics.period import period_summary
from src.app.figures import label_shifts
from src.app.main import build_headline


def _headline(end_a: float, end_b: float, start: str = "2025-12-23") -> str:
    """Titre sur 12 mois quand l'indice gagne 10 % et que A et B partent de 100."""
    prices = pd.DataFrame(
        {"indice": [1000.0, 1100.0], "A": [100.0, end_a], "B": [100.0, end_b]},
        index=pd.Index(pd.to_datetime([start, "2026-12-23"]), name="date"),
    )
    return build_headline(kpi_table(prices), period_summary(prices), 12)


@pytest.mark.parametrize(
    ("end_a", "end_b", "expected"),
    [
        (105.0, 90.0, "Sur 12 mois, ni Microsoft ni NVIDIA n'ont battu le NASDAQ Composite"),
        (120.0, 90.0, "Sur 12 mois, Microsoft a battu le NASDAQ Composite, pas NVIDIA"),
        (105.0, 130.0, "Sur 12 mois, NVIDIA a battu le NASDAQ Composite, pas Microsoft"),
        (120.0, 130.0, "Sur 12 mois, Microsoft et NVIDIA ont battu le NASDAQ Composite"),
    ],
)
def test_titre_selon_les_actions_qui_battent_l_indice(end_a, end_b, expected):
    assert _headline(end_a, end_b) == expected


def test_egalite_ne_bat_pas_l_indice():
    assert _headline(110.0, 110.0).startswith("Sur 12 mois, ni Microsoft ni NVIDIA")


def test_titre_donne_les_dates_si_les_donnees_sont_trop_courtes():
    assert _headline(120.0, 130.0, start="2026-11-23").startswith("Du 23/11/2026 au 23/12/2026, ")


def test_noms_de_courbe_proches_sont_ecartes():
    heights = {"indice": 50.0, "A": 52.0, "B": 200.0}
    shifts = label_shifts(heights, 15)
    placed = sorted(heights[name] + shifts[name] for name in heights)

    assert placed[1] - placed[0] >= 15
    assert placed[2] - placed[1] >= 15
    assert shifts["B"] == 0  # déjà assez loin des autres
