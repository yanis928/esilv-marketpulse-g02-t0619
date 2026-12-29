"""Tests de la page Dash et du graphique (ticket 9)."""

import pandas as pd

from src.app.figures import build_figure
from src.app.main import create_app


def _make_sample_prices() -> pd.DataFrame:
    dates = pd.date_range("2026-01-05", periods=3, freq="D", name="date")
    return pd.DataFrame(
        {
            "indice": [100.0, 102.0, 104.0],
            "A": [50.0, 55.0, 44.0],
            "B": [200.0, 210.0, 220.0],
        },
        index=dates,
    )


def test_build_figure_has_three_named_traces():
    prices = _make_sample_prices()
    base100 = prices.div(prices.iloc[0]).mul(100)
    fig = build_figure(base100)

    assert len(fig.data) == 3
    names = [trace.name for trace in fig.data]
    assert names == ["NASDAQ Composite", "Microsoft", "NVIDIA"]
    assert fig.layout.yaxis.title.text == "Base 100"


def test_create_app_returns_dash_instance():
    prices = _make_sample_prices()
    app = create_app(prices)

    assert app.layout is not None
