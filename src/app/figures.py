"""Construction des graphiques Plotly du dashboard MarketPulse."""

import pandas as pd
import plotly.graph_objects as go

SERIES_LABELS = {
    "indice": "NASDAQ Composite",
    "A": "Microsoft",
    "B": "NVIDIA",
}


def build_figure(base100: pd.DataFrame) -> go.Figure:
    """Construit un graphique en base 100 pour l'indice et les deux actions.

    Args:
        base100: Tableau pandas indexé par date avec les colonnes indice, A et B.

    Returns:
        Figure Plotly contenant trois courbes avec légende et axe « Base 100 ».
    """
    fig = go.Figure()

    for col in ("indice", "A", "B"):
        if col in base100.columns:
            fig.add_trace(
                go.Scatter(
                    x=base100.index,
                    y=base100[col],
                    mode="lines",
                    name=SERIES_LABELS[col],
                )
            )

    fig.update_layout(
        title="Évolution comparée en base 100",
        xaxis_title="Date",
        yaxis_title="Base 100",
        legend_title_text="Séries",
        hovermode="x unified",
    )
    return fig
