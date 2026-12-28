# MarketPulse : cahier des charges

**Statut : indice et actifs arrêtés par l'équipe.** Version du 28 décembre 2026.
Les informations manquantes sont signalées par « à confirmer ».

## 1. Équipe et calendrier

| Membre | Rôle |
|---|---|
| Yanis | Fondations du dépôt, filtre de période, livraison. Référent |
| Victor | Données : téléchargement, nettoyage, erreurs |
| Jonas | Calculs financiers |
| Stéphane | Dashboard Dash |

| Étape | Date ou statut |
|---|---|
| Objectif interne de rendu | 30 décembre 2026 au soir |
| Date de rendu officielle | À confirmer |
| Mode de rendu officiel | À confirmer |
| Choix de l'indice et des actifs | Arrêté par l'équipe, l'intervenant lui ayant laissé la décision |

## 2. Question financière et public

**Question :** sur un an, Microsoft et NVIDIA ont-elles fait mieux ou moins bien que l'indice
NASDAQ Composite, et de combien ?

**Public visé :** étudiants et investisseurs débutants qui veulent comparer deux actions à leur
indice, sans conseil d'achat.

## 3. Indice et actifs

| Clé | Nom | Ticker | Place de cotation | Source |
|---|---|---|---|---|
| `indice` | NASDAQ Composite | `^IXIC` | Indice calculé par Nasdaq, non coté | Yahoo Finance via yfinance |
| `A` | Microsoft | `MSFT` | Nasdaq (États-Unis) | Yahoo Finance via yfinance |
| `B` | NVIDIA | `NVDA` | Nasdaq (États-Unis) | Yahoo Finance via yfinance |

**Justification :** les deux actions sont cotées sur le Nasdaq et
font partie de l'indice, qui est donc un point de comparaison cohérent. Elles sont cotées en
dollars, ce qui évite toute conversion de devise.

## 4. Données

| Élément | Choix |
|---|---|
| Période | Du 23/12/2025 au 23/12/2026 inclus |
| Fréquence | Journalière (jours de bourse) |
| Champ de prix | Clôture |
| Ajustement | Clôture ajustée des dividendes et des divisions d'actions |
| Dates manquantes | On garde seulement les dates communes aux trois séries |

Aucun prix n'est inventé ni recopié d'un jour à l'autre : si une série n'a pas de prix à une date,
cette date est retirée pour les trois séries.

Dans `src/config.py`, `END` vaut `2026-12-24`, car la date de fin est exclue du téléchargement.

## 5. Indicateurs (KPI)

| KPI | Définition | Priorité |
|---|---|---|
| Premier et dernier prix | Prix à la première et à la dernière date commune | Obligatoire |
| Performance | (dernier prix / premier prix − 1) × 100, en % | Obligatoire |
| Écart avec l'indice | Performance de l'action − performance de l'indice, en points de pourcentage | Obligatoire |
| Volatilité annualisée | Écart-type des rendements journaliers × √252 | Facultatif |
| Drawdown maximal | Plus forte baisse depuis un sommet précédent, en nombre négatif (-0,20 pour -20 %), affiché en % | Facultatif |
| Corrélation | Lien entre les rendements journaliers : entre chaque action et l'indice, et entre les deux actions | Facultatif |

**Exemple fictif :** si une action gagne 15 % et l'indice 10 %, l'écart est de +5 points de
pourcentage.

## 6. Dashboard

- **Graphique :** trois courbes en base 100 (prix / premier prix × 100). Elles partent toutes de
  100, ce qui permet de comparer des prix de niveaux très différents.
- **Cartes de KPI :** une par série.
- **Choix de la période :** 1, 3, 6 ou 12 mois. Le graphique et les cartes de KPI sont recalculés
  sur la période choisie, et la base 100 repart de 100 au début de cette période.
- **Erreurs :** messages clairs si les données sont indisponibles.
- **Mode échantillon :** données de secours, clairement signalées comme **fictives** à l'écran.

## 7. Architecture

Le code est séparé en trois parties : `src/data` fournit les prix, `src/analytics` les transforme en
résultats et `src/app` les affiche. Les tickers et les dates sont dans `src/config.py`.

État de `main` au 28 décembre 2026 :

| Dossier | Rôle | Existe | Prévu |
|---|---|---|---|
| `src/data` | Obtenir et nettoyer les prix | Dossier créé, sans code | `loader.py` (#3), `cleaning.py` (#4), `errors.py` et `sample.py` (#5) |
| `src/analytics` | Calculer | `performance.py` (#6), `period.py` (#13) | `kpi.py` (#7), `risk.py` (#8, facultatif) |
| `src/app` | Afficher le dashboard | Dossier créé, sans code | `main.py` et `figures.py` (#9), cartes et choix de la période (#10), `data_source.py` (#11) |

Les trois parties échangent le même tableau pandas : une ligne par jour, un index `date` trié et
trois colonnes de prix, `indice`, `A` et `B`.

## 8. Tickets

Les critères d'acceptation de chaque ticket sont dans les Issues GitHub.

| Issue | Développe | Relit |
|---|---|---|
| [#1 Fondations du dépôt et CI](https://github.com/yanis928/-Projet_Python_git_linux/issues/1) | Yanis | Victor |
| [#2 Cahier des charges PROJECT_SCOPE.md](https://github.com/yanis928/-Projet_Python_git_linux/issues/2) | Yanis | Jonas |
| [#3 Téléchargement des trois séries](https://github.com/yanis928/-Projet_Python_git_linux/issues/3) | Victor | Jonas |
| [#4 Nettoyage et alignement des dates](https://github.com/yanis928/-Projet_Python_git_linux/issues/4) | Victor | Yanis |
| [#5 Erreurs de données et mode hors ligne](https://github.com/yanis928/-Projet_Python_git_linux/issues/5) | Victor | Stéphane |
| [#6 Rendements, performance et base 100](https://github.com/yanis928/-Projet_Python_git_linux/issues/6) | Jonas | Victor |
| [#7 Écarts avec l'indice et tableau de KPI](https://github.com/yanis928/-Projet_Python_git_linux/issues/7) | Jonas | Stéphane |
| [#8 Indicateurs de risque](https://github.com/yanis928/-Projet_Python_git_linux/issues/8) | Jonas | Yanis |
| [#9 Page Dash et graphique des trois courbes](https://github.com/yanis928/-Projet_Python_git_linux/issues/9) | Stéphane | Jonas |
| [#10 Cartes de KPI et choix de la période](https://github.com/yanis928/-Projet_Python_git_linux/issues/10) | Stéphane | Victor |
| [#11 Données réelles et messages d'erreur](https://github.com/yanis928/-Projet_Python_git_linux/issues/11) | Stéphane | Yanis |
| [#12 Recette finale, README et version 1.0.0](https://github.com/yanis928/-Projet_Python_git_linux/issues/12) | Yanis | Stéphane |
| [#13 Filtre de période](https://github.com/yanis928/-Projet_Python_git_linux/issues/13) | Yanis | Stéphane |

## 9. Lancement et tests

- **Lancement prévu :** `python -m src.app.main` (pas encore disponible).
- **Tests :** `pytest -q`, sans accès réseau, avec des données fictives.
- **Qualité :** `ruff check .` et `ruff format --check .`.
- **CI :** GitHub Actions lance ces contrôles sur chaque pull request et à chaque push sur `main`.

## 10. Risques et limites

| Risque | Réponse prévue |
|---|---|
| Panne de Yahoo Finance | Message d'erreur clair et mode échantillon signalé comme fictif |
| Dates décalées entre les séries | Conserver seulement les dates communes |
| Retard d'un ticket | Traiter d'abord les KPI obligatoires |
| Conflits Git | Une branche par ticket et une pull request relue avant fusion |

**Limites de la comparaison :**

- `^IXIC` ne tient pas compte des dividendes, alors que la clôture ajustée des actions les intègre.
  La comparaison avantage donc légèrement les actions.
- Microsoft et NVIDIA font partie de l'indice : elles influencent la référence à laquelle on les
  compare.

## 11. Exclusions

- L'action Apple.
- Les prévisions de cours.
- Le conseil en investissement : MarketPulse décrit le passé et ne recommande aucun achat.
- Le déploiement en ligne.
