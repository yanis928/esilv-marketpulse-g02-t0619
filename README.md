# MarketPulse

Projet étudiant : une application Python avec un dashboard Dash qui compare deux actions
(Microsoft et Nvidia) à un indice (Nasdaq Composite) sur un an.

Les valeurs suivies et la période sont définies dans `src/config.py`.

## Installation

Prérequis : Git et Python 3.12.

Le dépôt est **privé** : pour le cloner, il faut un compte GitHub qui y a accès.

```
git clone https://github.com/yanis928/esilv-marketpulse-g02-t0619
cd ./esilv-marketpulse-g02-t0619
```

Avec **GitHub Codespaces**, Python 3.12 est fourni et le dépôt est déjà cloné : il reste à suivre les
commandes Linux ci-dessous.

Sous Windows, avec PowerShell, depuis la racine du dépôt :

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

## Lancer l'application

Depuis la racine du dépôt, avec l'environnement virtuel activé :

```
python -m src.app.main
```

Sous Linux, macOS ou Git Bash, le script suivant fait la même chose depuis n'importe quel dossier :

```bash
bash scripts/run.sh
```

Il faut ensuite ouvrir dans un navigateur l'adresse affichée dans le terminal. `Ctrl+C` arrête
l'application.

**Mode échantillon :** pour lancer l'application hors ligne, avec des **données fictives**, il faut
mettre la variable d'environnement `MARKETPULSE_SAMPLE` à `1`.

Sous Windows, avec PowerShell :

```powershell
$env:MARKETPULSE_SAMPLE = "1"
python -m src.app.main
```

Sous Linux ou macOS :

```bash
export MARKETPULSE_SAMPLE=1
python -m src.app.main
```

La variable reste active dans le terminal. Pour revenir aux données réelles, il faut la supprimer
avec `Remove-Item Env:MARKETPULSE_SAMPLE` sous PowerShell, ou `unset MARKETPULSE_SAMPLE` sous Linux
et macOS.

Sous Linux, macOS ou Git Bash, l'option `--demo` du script active ce mode pour un seul lancement :

```bash
bash scripts/run.sh --demo
```

## Hypothèses et limites

Le cahier des charges complet est dans [docs/PROJECT_SCOPE.md](docs/PROJECT_SCOPE.md).

**Hypothèses :**

- Les prix sont des clôtures journalières ajustées, du 23/12/2025 au 23/12/2026 inclus.
- Seules les dates communes aux trois séries sont gardées. Aucun prix manquant n'est inventé.
- Les courbes sont en base 100 : elles partent toutes de 100 au début de la période choisie.
- La volatilité annualisée suppose **252 jours de bourse par an** : on multiplie l'écart-type des
  rendements journaliers par la racine de 252.

**Limites :**

- L'indice `^IXIC` ne compte pas les dividendes, alors que la clôture ajustée des actions les
  intègre. La comparaison avantage donc légèrement les actions.
- Microsoft et NVIDIA font partie de l'indice auquel on les compare.
- Les données dépendent de Yahoo Finance, qui peut être indisponible.
- MarketPulse décrit le passé : ce n'est ni une prévision ni un conseil en investissement.

## Données de test

Le fichier `tests/fixtures/prices_sample.csv` contient des **données fictives**, inventées pour
les tests. Ce ne sont pas de vrais cours de bourse. Les tests n'appellent jamais Yahoo Finance.

## Source des données

Les prix viennent de Yahoo Finance, via la bibliothèque `yfinance`. On utilise la **clôture
ajustée** (`auto_adjust=True`) : elle corrige les dividendes et les divisions d'actions. Sans
cette correction, une division ferait croire à une chute brutale du cours alors que
l'actionnaire n'a rien perdu.
