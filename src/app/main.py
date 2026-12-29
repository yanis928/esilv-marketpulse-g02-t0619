"""Application Dash MarketPulse."""

import pandas as pd
from dash import Dash, Input, Output, dcc, html

from src.analytics.kpi import kpi_table
from src.analytics.performance import to_base100
from src.analytics.period import period_summary, select_period
from src.app.data_source import get_prices
from src.app.figures import build_figure
from src.data.errors import DataUnavailableError

NAMES = {"indice": "NASDAQ Composite", "A": "Microsoft", "B": "NVIDIA"}
PERIOD_OPTIONS = [
    {"label": "1 mois", "value": 1},
    {"label": "3 mois", "value": 3},
    {"label": "6 mois", "value": 6},
    {"label": "12 mois", "value": 12},
]


def update_view(prices: pd.DataFrame, months: int) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Filtre la période puis recalcule la base 100, les KPI et le résumé."""
    filtered = select_period(prices, months)
    base100 = to_base100(filtered)
    kpi = kpi_table(filtered)
    summary = period_summary(filtered)
    return base100, kpi, summary


def _format_period(summary: dict) -> str:
    """Formate le résumé de la période pour l'affichage."""
    debut = summary["debut"].strftime("%Y-%m-%d")
    fin = summary["fin"].strftime("%Y-%m-%d")
    seances = summary["seances"]
    return f"Période : du {debut} au {fin} ({seances} séances) | Fréquence : journalière | Unité : base 100"


def _build_kpi_cards(kpi: pd.DataFrame) -> list[html.Div]:
    """Construit une carte de KPI par série."""
    cards: list[html.Div] = []
    for key in ["indice", "A", "B"]:
        row = kpi.loc[key]
        perf = f"{row['performance']:+.2f} %"
        children = [
            html.H3(NAMES[key]),
            html.P(f"Performance : {perf}"),
        ]
        if key != "indice":
            ecart = f"{row['ecart_indice']:+.2f} pts"
            children.append(html.P(f"Écart vs indice : {ecart}"))
        cards.append(
            html.Div(
                children,
                style={
                    "border": "1px solid #ddd",
                    "borderRadius": "8px",
                    "padding": "12px 16px",
                    "minWidth": "180px",
                },
            )
        )
    return cards


def create_app(
    prices: pd.DataFrame | None = None,
    *,
    is_sample: bool = False,
    error_message: str | None = None,
) -> Dash:
    """Crée l'application Dash avec les prix fournis ou un message d'erreur."""
    app = Dash(__name__)
    title = f"MarketPulse — {NAMES['indice']}, {NAMES['A']} et {NAMES['B']}"

    if error_message is not None or prices is None:
        message = error_message or "Données indisponibles."
        app.layout = html.Div(
            [
                html.H1(title),
                html.Div(
                    message,
                    id="error-message",
                    style={
                        "color": "#a00",
                        "border": "1px solid #a00",
                        "padding": "12px 16px",
                        "borderRadius": "8px",
                    },
                ),
            ]
        )
        return app

    base100, kpi, summary = update_view(prices, 12)
    header: list = [html.H1(title)]
    if is_sample:
        header.append(html.P("Données fictives de test", style={"fontWeight": "bold"}))

    app.layout = html.Div(
        [
            *header,
            html.Div(
                [
                    html.Label("Période : "),
                    dcc.RadioItems(
                        id="period-selector",
                        options=PERIOD_OPTIONS,
                        value=12,
                        inline=True,
                    ),
                ],
                style={"marginBottom": "12px"},
            ),
            html.P(_format_period(summary), id="period-summary"),
            html.Div(
                _build_kpi_cards(kpi),
                id="kpi-cards",
                style={"display": "flex", "gap": "12px", "marginBottom": "16px"},
            ),
            dcc.Graph(id="performance-graph", figure=build_figure(base100)),
        ]
    )

    @app.callback(
        Output("performance-graph", "figure"),
        Output("kpi-cards", "children"),
        Output("period-summary", "children"),
        Input("period-selector", "value"),
    )
    def refresh_dashboard(months: int):
        new_base100, new_kpi, new_summary = update_view(prices, months)
        return build_figure(new_base100), _build_kpi_cards(new_kpi), _format_period(new_summary)

    return app


def build_app() -> Dash:
    """Charge les prix via get_prices() et gère les erreurs sans bascule silencieuse."""
    try:
        prices, is_sample = get_prices()
    except (DataUnavailableError, ValueError) as exc:
        return create_app(None, error_message=str(exc))
    return create_app(prices, is_sample=is_sample)


if __name__ == "__main__":
    dash_app = build_app()
    dash_app.run(debug=False)
