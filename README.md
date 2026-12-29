# MarketPulse

Projet étudiant : une application Python avec un dashboard Dash qui compare deux actions
(Microsoft et Nvidia) à un indice (Nasdaq Composite) sur un an.

Les valeurs suivies et la période sont définies dans `src/config.py`.

## Installation

Prérequis : Python 3.12. Sous Windows, avec PowerShell, depuis la racine du dépôt :

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Sous Linux ou macOS :

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Lancer les tests

```
ruff check .
ruff format --check .
pytest -q
```

Ces trois commandes sont aussi lancées par la CI sur chaque pull request.

## Données de test

Le fichier `tests/fixtures/prices_sample.csv` contient des **données fictives**, inventées pour
les tests. Ce ne sont pas de vrais cours de bourse. Les tests n'appellent jamais Yahoo Finance.

## Hypothèse de calcul

La volatilité annualisée suppose **252 jours de bourse par an** : on multiplie l'écart-type des
rendements journaliers par la racine de 252.

## Source des données

Les prix viennent de Yahoo Finance, via la bibliothèque `yfinance`. On utilise la **clôture
ajustée** (`auto_adjust=True`) : elle corrige les dividendes et les divisions d'actions. Sans
cette correction, une division ferait croire à une chute brutale du cours alors que
l'actionnaire n'a rien perdu.

## Lancement du dashboard

python -m src.app.main

Mode hors ligne (données fictives) :
- Windows (PowerShell) : $env:MARKETPULSE_SAMPLE = "1"
- Mac / Linux : export MARKETPULSE_SAMPLE=1

