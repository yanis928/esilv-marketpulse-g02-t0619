"""Prix fictifs, pour utiliser l'application sans réseau."""

from pathlib import Path

import pandas as pd

# Chemin construit depuis ce fichier : il marche quel que soit le dossier de lancement.
SAMPLE_PATH = Path(__file__).resolve().parents[2] / "tests" / "fixtures" / "prices_sample.csv"


def load_sample() -> pd.DataFrame:
    """Lit les prix fictifs au format commun (index `date`, colonnes indice, A, B)."""
    return pd.read_csv(SAMPLE_PATH, parse_dates=["date"], index_col="date")
