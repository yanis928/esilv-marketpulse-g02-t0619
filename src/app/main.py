"""Application Dash MarketPulse."""

import pandas as pd
from dash import Dash, Input, Output, dcc, html

from src.analytics.kpi import kpi_table
from src.analytics.performance import to_base100
from src.analytics.period import period_summary, select_period
from src.app.data_source import get_prices
from src.app.figures import GRAPH_CONFIG, build_figure
from src.config import TICKERS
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


def _format_date(date: pd.Timestamp) -> str:
    """Écrit une date au format français, par exemple 23/12/2025."""
    return date.strftime("%d/%m/%Y")


def _format_signed(value: float, unit: str) -> str:
    """Écrit un nombre signé au format français, par exemple +6,23 %."""
    rounded = round(value, 2) + 0.0  # + 0.0 évite d'afficher « -0,00 »
    return f"{rounded:+.2f}".replace(".", ",") + f"\u00a0{unit}"


def _format_period(summary: dict) -> str:
    """Formate le résumé de la période pour l'affichage."""
    debut = _format_date(summary["debut"])
    fin = _format_date(summary["fin"])
    seances = summary["seances"]
    return f"Période : du {debut} au {fin} ({seances} séances) | Fréquence : journalière | Unité : base 100"


def build_headline(kpi: pd.DataFrame, summary: dict, months: int) -> str:
    """Résume en une phrase quelles actions ont battu l'indice sur la période.

    Une action bat l'indice si son écart affiché (deux décimales) est positif. Si les données
    ne couvrent pas les mois demandés, la phrase donne les dates réelles.
    """
    expected_start = summary["fin"] - pd.DateOffset(months=months)
    # Une semaine de marge : la période peut commencer après un week-end ou un jour férié.
    if summary["debut"] > expected_start + pd.Timedelta(days=7):
        period = f"Du {_format_date(summary['debut'])} au {_format_date(summary['fin'])}"
    else:
        period = f"Sur {months} mois"

    index, a, b = NAMES["indice"], NAMES["A"], NAMES["B"]
    winners = [key for key in ("A", "B") if round(kpi.loc[key, "ecart_indice"], 2) > 0]
    if len(winners) == 2:
        return f"{period}, {a} et {b} ont battu le {index}"
    if winners == ["A"]:
        return f"{period}, {a} a battu le {index}, pas {b}"
    if winners == ["B"]:
        return f"{period}, {b} a battu le {index}, pas {a}"
    return f"{period}, ni {a} ni {b} n'ont battu le {index}"


def _performance_class(performance: float) -> str:
    """Renvoie les classes CSS de la performance : verte, rouge ou neutre si elle s'affiche 0."""
    rounded = round(performance, 2)
    if rounded > 0:
        return "kpi-value positive"
    if rounded < 0:
        return "kpi-value negative"
    return "kpi-value"


def _build_kpi_cards(kpi: pd.DataFrame) -> list[html.Div]:
    """Construit une colonne de KPI par série."""
    cards: list[html.Div] = []
    for key in ["indice", "A", "B"]:
        row = kpi.loc[key]
        if key == "indice":
            note = "Indice de référence"
        else:
            note = f"Écart avec l'indice : {_format_signed(row['ecart_indice'], 'pts')}"
        cards.append(
            html.Div(
                [
                    html.H3(
                        [NAMES[key], " ", html.Span(TICKERS[key], className="ticker")],
                        className="kpi-name",
                    ),
                    html.P(
                        _format_signed(row["performance"], "%"),
                        className=_performance_class(row["performance"]),
                    ),
                    html.P(note, className="kpi-note"),
                ],
                className="kpi",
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
    app = Dash(__name__, title="MarketPulse", update_title=None)
    brand = html.P("MarketPulse", className="brand")

    if error_message is not None or prices is None:
        message = error_message or "Données indisponibles."
        app.layout = html.Div(
            [
                brand,
                html.H1("Données indisponibles"),
                html.Div(message, id="error-message", className="error-message", role="alert"),
            ],
            className="page",
        )
        return app

    base100, kpi, summary = update_view(prices, 12)
    banner: list = []
    source = "Source : Yahoo Finance, clôtures ajustées."
    if is_sample:
        banner.append(html.P("Données fictives de test", className="sample-banner"))
        source = "Source : données fictives, sans lien avec les cours réels."

    app.layout = html.Div(
        [
            brand,
            *banner,
            html.H1(build_headline(kpi, summary, 12), id="headline"),
            html.Div(
                [
                    dcc.RadioItems(
                        id="period-selector",
                        options=PERIOD_OPTIONS,
                        value=12,
                        inline=True,
                        className="period-tabs",
                    ),
                    html.P(
                        _format_period(summary), id="period-summary", className="period-summary"
                    ),
                ],
                className="period",
            ),
            html.H2("Performance sur la période"),
            html.Div(_build_kpi_cards(kpi), id="kpi-cards", className="kpi-row"),
            html.H2("Évolution comparée en base 100"),
            # La hauteur est fixée sur ce bloc (style.css) : le graphique le remplit.
            html.Div(
                dcc.Graph(
                    id="performance-graph",
                    figure=build_figure(base100),
                    config=GRAPH_CONFIG,
                    responsive=True,
                ),
                className="chart",
            ),
            html.Footer(source, className="source"),
        ],
        className="page",
    )

    @app.callback(
        Output("performance-graph", "figure"),
        Output("kpi-cards", "children"),
        Output("period-summary", "children"),
        Output("headline", "children"),
        Input("period-selector", "value"),
    )
    def refresh_dashboard(months: int):
        new_base100, new_kpi, new_summary = update_view(prices, months)
        return (
            build_figure(new_base100),
            _build_kpi_cards(new_kpi),
            _format_period(new_summary),
            build_headline(new_kpi, new_summary, months),
        )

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
