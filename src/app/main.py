"""Point d'entrée du dashboard Dash MarketPulse."""

from pathlib import Path

import pandas as pd
from dash import Dash, dcc, html

from src.analytics.performance import to_base100
from src.app.figures import build_figure

SAMPLE_PATH = Path(__file__).resolve().parents[2] / "tests" / "fixtures" / "prices_sample.csv"


def load_sample_prices() -> pd.DataFrame:
    """Charge le fichier de prix fictifs au format commun."""
    df = pd.read_csv(SAMPLE_PATH, parse_dates=["date"]).set_index("date")
    df.index.name = "date"
    return df.sort_index()


def create_app(prices: pd.DataFrame) -> Dash:
    """Crée et configure l'application Dash à partir d'un tableau de prix.

    Args:
        prices: Tableau pandas indexé par date avec les colonnes indice, A et B.

    Returns:
        Instance Dash prête à être lancée.
    """
    base100 = to_base100(prices)
    fig = build_figure(base100)

    start_date = prices.index.min().strftime("%Y-%m-%d")
    end_date = prices.index.max().strftime("%Y-%m-%d")

    app = Dash(__name__)
    app.layout = html.Div(
        [
            html.H1("MarketPulse — NASDAQ Composite, Microsoft et NVIDIA"),
            html.Div("Données fictives de test", style={"fontWeight": "bold"}),
            html.P(
                f"Période : du {start_date} au {end_date} | "
                "Fréquence : journalière | Unité : base 100"
            ),
            dcc.Graph(id="performance-graph", figure=fig),
        ]
    )
    return app


if __name__ == "__main__":
    sample_prices = load_sample_prices()
    application = create_app(sample_prices)
    application.run(debug=False)
