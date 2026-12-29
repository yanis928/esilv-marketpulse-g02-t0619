"""Construction des graphiques Plotly du dashboard MarketPulse."""

import pandas as pd
import plotly.graph_objects as go

SERIES_LABELS = {
    "indice": "NASDAQ Composite",
    "A": "Microsoft",
    "B": "NVIDIA",
}

SERIES_COLORS = {
    "indice": "#374151",  # gris foncé
    "A": "#1f5fbf",  # bleu
    "B": "#c25700",  # orange
}

FONT_FAMILY = "Arial, Helvetica, sans-serif"
TEXT_COLOR = "#555555"
GRID_COLOR = "#eeeeee"
AXIS_COLOR = "#cccccc"
REFERENCE_COLOR = "#999999"

MARGIN = {"l": 52, "r": 124, "t": 12, "b": 40}
# Hauteur du graphique sur petit écran (voir .chart dans style.css), la plus petite possible.
MIN_CHART_HEIGHT = 340
LABEL_GAP = 15  # écart minimal entre deux noms de courbe, en pixels

# Réglages passés à dcc.Graph. Plotly n'embarque que l'anglais : on lui donne le français.
GRAPH_CONFIG = {
    "displayModeBar": False,
    "doubleClick": "reset",  # un double-clic revient à la vue de départ
    "locale": "fr",
    "locales": {
        "fr": {
            "dictionary": {"Double-click to zoom back out": "Double-cliquez pour dézoomer"},
            "format": {
                "days": ["dimanche", "lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi"],
                "shortDays": ["dim.", "lun.", "mar.", "mer.", "jeu.", "ven.", "sam."],
                "months": [
                    "janvier",
                    "février",
                    "mars",
                    "avril",
                    "mai",
                    "juin",
                    "juillet",
                    "août",
                    "septembre",
                    "octobre",
                    "novembre",
                    "décembre",
                ],
                "shortMonths": [
                    "janv.",
                    "févr.",
                    "mars",
                    "avr.",
                    "mai",
                    "juin",
                    "juil.",
                    "août",
                    "sept.",
                    "oct.",
                    "nov.",
                    "déc.",
                ],
                "date": "%d/%m/%Y",
            },
        }
    },
}


def label_shifts(heights: dict[str, float], gap: float) -> dict[str, float]:
    """Calcule de combien décaler chaque nom de courbe pour éviter les chevauchements.

    Le nom du milieu ne bouge pas : ceux du dessus sont poussés vers le haut et ceux du
    dessous vers le bas, seulement s'ils sont trop proches.

    Args:
        heights: Hauteur de la fin de chaque courbe, en pixels.
        gap: Écart minimal voulu entre deux noms, en pixels.

    Returns:
        Décalage vertical de chaque nom, en pixels (positif vers le haut).
    """
    names = sorted(heights, key=heights.get)
    middle = len(names) // 2
    placed = dict(heights)
    for i in range(middle + 1, len(names)):
        placed[names[i]] = max(heights[names[i]], placed[names[i - 1]] + gap)
    for i in range(middle - 1, -1, -1):
        placed[names[i]] = min(heights[names[i]], placed[names[i + 1]] - gap)
    return {name: placed[name] - heights[name] for name in names}


def build_figure(base100: pd.DataFrame) -> go.Figure:
    """Construit un graphique en base 100 pour l'indice et les deux actions.

    Args:
        base100: Tableau pandas indexé par date avec les colonnes indice, A et B.

    Returns:
        Figure Plotly contenant trois courbes nommées à leur extrémité et l'axe « Base 100 ».
    """
    fig = go.Figure()
    columns = [col for col in ("indice", "A", "B") if col in base100.columns]

    for col in columns:
        fig.add_trace(
            go.Scatter(
                x=base100.index,
                y=base100[col],
                mode="lines",
                name=SERIES_LABELS[col],
                line={"color": SERIES_COLORS[col], "width": 1.75},
            )
        )

    # L'échelle est fixée ici pour connaître la position des noms en pixels.
    low = min(base100[columns].min().min(), 100)
    high = max(base100[columns].max().max(), 100)
    padding = (high - low) * 0.05 or 1
    low, high = low - padding, high + padding

    # Calculé pour le plus petit graphique : sur un plus grand, les noms s'écartent encore.
    plot_height = MIN_CHART_HEIGHT - MARGIN["t"] - MARGIN["b"]
    last = base100[columns].iloc[-1]
    heights = {col: (last[col] - low) / (high - low) * plot_height for col in columns}
    for col, shift in label_shifts(heights, LABEL_GAP).items():
        fig.add_annotation(
            x=base100.index[-1],
            y=last[col],
            text=SERIES_LABELS[col],
            font={"color": SERIES_COLORS[col], "size": 12},
            showarrow=False,
            xanchor="left",
            xshift=4,
            yshift=shift,
        )

    fig.add_hline(y=100, line={"color": REFERENCE_COLOR, "width": 1}, layer="below")
    fig.update_layout(
        yaxis_title="Base 100",
        showlegend=False,
        hovermode="x unified",
        hoverdistance=-1,  # toujours la séance la plus proche, même entre deux points éloignés
        hoverlabel={"bgcolor": "white", "bordercolor": AXIS_COLOR, "namelength": -1},
        paper_bgcolor="white",
        plot_bgcolor="white",
        font={"family": FONT_FAMILY, "size": 12, "color": TEXT_COLOR},
        separators=", ",  # virgule décimale, espace pour les milliers
        margin=MARGIN,
    )
    fig.update_xaxes(
        # Bornes fixées : sinon Plotly allonge l'axe pour faire tenir les noms des courbes.
        range=[base100.index[0], base100.index[-1]],
        showgrid=False,
        linecolor=AXIS_COLOR,
        ticks="outside",
        tickcolor=AXIS_COLOR,
        tickangle=0,
        # Jour et mois sur une courte période, mois et année sinon.
        tickformatstops=[
            {"dtickrange": [None, "M1"], "value": "%-d<br>%b"},
            {"dtickrange": ["M1", None], "value": "%b<br>%Y"},
        ],
        hoverformat="%d/%m/%Y",
    )
    fig.update_yaxes(range=[low, high], gridcolor=GRID_COLOR, zeroline=False, hoverformat=".2f")
    return fig
