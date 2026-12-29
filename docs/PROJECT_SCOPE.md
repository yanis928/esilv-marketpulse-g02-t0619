# MarketPulse : cahier des charges

**Statut : indice et actifs arrêtés par l'équipe.** Version du 29 décembre 2026.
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
| Premier et dernier prix | Prix à la première et à la dernière date de la période choisie | Obligatoire (calculé, non affiché) |
| Performance | (dernier prix / premier prix − 1) × 100, en % | Obligatoire |
| Écart avec l'indice | Performance de l'action − performance de l'indice, en points de pourcentage | Obligatoire |
| Volatilité annualisée | Écart-type des rendements journaliers × √252 | Facultatif |
| Drawdown maximal | Plus forte baisse depuis un sommet précédent, en nombre négatif (-0,20 pour -20 %) | Facultatif |
| Corrélation | Lien entre les rendements journaliers : entre chaque action et l'indice, et entre les deux actions | Facultatif |

Le premier et le dernier prix sont calculés par `kpi_table`, mais ne sont pas affichés dans les
cartes de KPI.

**Exemple fictif :** si une action gagne 15 % et l'indice 10 %, l'écart est de +5 points de
pourcentage.

## 6. Dashboard

La page est sobre, sur fond blanc. De haut en bas, elle contient :

- **Titre :** une phrase qui dit quelles actions ont battu l'indice sur la période choisie. Si les
  données ne couvrent pas toute la durée demandée, elle donne les dates réelles.
- **Choix de la période :** 1, 3, 6 ou 12 mois (12 par défaut), sous forme d'onglets en texte. À côté
  sont rappelés les dates, le nombre de séances, la fréquence et l'unité. Le titre, le graphique et
  les cartes de KPI sont recalculés sur la période choisie, et la base 100 repart de 100 au début de
  cette période.
- **Cartes de KPI :** une par série, présentées en trois colonnes, avec le nom, le ticker et la
  performance. Celle-ci est en vert si elle est positive, en rouge si elle est négative. Les deux
  actions ont en plus l'écart avec l'indice.
- **Graphique :** trois courbes en base 100 (prix / premier prix × 100). Elles partent toutes de
  100, ce qui permet de comparer des prix de niveaux très différents. Chaque courbe a sa couleur et
  son nom à son extrémité, sans légende séparée. Une ligne horizontale marque le niveau 100. Au
  survol, une infobulle donne les valeurs des trois courbes à la même date.
- **Source des données :** rappelée en bas de page.

La page s'adapte aux cas suivants :

- **Petits écrans :** les cartes de KPI passent sur une ligne par série et le graphique est moins haut.
- **Erreurs :** si Yahoo Finance est indisponible, la page affiche un message d'erreur clair. Elle ne
  bascule jamais seule sur les données fictives.
- **Mode échantillon :** choisi au lancement avec la variable d'environnement
  `MARKETPULSE_SAMPLE=1`. Un bandeau jaune en haut de page et la source en bas de page signalent que
  les données sont **fictives**.

## 7. Architecture

Le code est séparé en trois parties : `src/data` fournit les prix, `src/analytics` les transforme en
résultats et `src/app` les affiche. Les tickers et les dates sont dans `src/config.py`.

| Dossier | Rôle | Fichiers |
|---|---|---|
| `src/data` | Obtenir et nettoyer les prix | `loader.py` (téléchargement), `cleaning.py` (dates communes), `errors.py` (erreurs de données), `sample.py` (mode échantillon) |
| `src/analytics` | Calculer | `performance.py` (rendements, performance, base 100), `period.py` (filtre de période), `kpi.py` (tableau de KPI), `risk.py` (indicateurs de risque) |
| `src/app` | Afficher le dashboard | `main.py` (page et interactions), `figures.py` (graphique), `data_source.py` (choix de la source des prix), `assets/style.css` (apparence de la page, chargé automatiquement par Dash) |

**Du téléchargement à l'affichage :**

1. **Prix :** par défaut, les prix viennent de Yahoo Finance et sont alignés sur les dates communes.
   Si Yahoo Finance est indisponible, la page affiche un message d'erreur. Les prix fictifs ne sont
   utilisés que si `MARKETPULSE_SAMPLE=1`.
2. **Période :** le tableau est filtré sur les 1, 3, 6 ou 12 derniers mois (12 par défaut).
3. **Calculs :** la base 100 et les KPI sont calculés sur la période filtrée, donc recalculés à
   chaque changement de période.
4. **Affichage :** le graphique montre les trois courbes. Les cartes montrent la performance de
   chaque série et, pour les deux actions, l'écart avec l'indice.

`kpi_table` calcule aussi le premier et le dernier prix, qui ne sont pas affichés dans les cartes. Les
indicateurs de risque (volatilité annualisée, drawdown maximal et corrélation) sont calculés dans
`src/analytics/risk.py`, mais ne sont pas affichés dans le dashboard.

Les prix circulent entre les trois parties dans un même tableau pandas : une ligne par jour, un
index `date` trié et trois colonnes, `indice`, `A` et `B`.

## 8. Tickets

Les critères d'acceptation de chaque ticket sont dans les Issues GitHub.

| Issue | Développe | Relit |
|---|---|---|
| [#1 Fondations du dépôt et CI](https://github.com/yanis928/esilv-marketpulse-g02-t0619/issues/1) | Yanis | Victor |
| [#2 Cahier des charges PROJECT_SCOPE.md](https://github.com/yanis928/esilv-marketpulse-g02-t0619/issues/2) | Yanis | Jonas |
| [#3 Téléchargement des trois séries](https://github.com/yanis928/esilv-marketpulse-g02-t0619/issues/3) | Victor | Jonas |
| [#4 Nettoyage et alignement des dates](https://github.com/yanis928/esilv-marketpulse-g02-t0619/issues/4) | Victor | Yanis |
| [#5 Erreurs de données et mode hors ligne](https://github.com/yanis928/esilv-marketpulse-g02-t0619/issues/5) | Victor | Stéphane |
| [#6 Rendements, performance et base 100](https://github.com/yanis928/esilv-marketpulse-g02-t0619/issues/6) | Jonas | Victor |
| [#7 Écarts avec l'indice et tableau de KPI](https://github.com/yanis928/esilv-marketpulse-g02-t0619/issues/7) | Jonas | Stéphane |
| [#8 Indicateurs de risque](https://github.com/yanis928/esilv-marketpulse-g02-t0619/issues/8) | Jonas | Yanis |
| [#9 Page Dash et graphique des trois courbes](https://github.com/yanis928/esilv-marketpulse-g02-t0619/issues/9) | Stéphane | Jonas |
| [#10 Cartes de KPI et choix de la période](https://github.com/yanis928/esilv-marketpulse-g02-t0619/issues/10) | Stéphane | Victor |
| [#11 Données réelles et messages d'erreur](https://github.com/yanis928/esilv-marketpulse-g02-t0619/issues/11) | Stéphane | Yanis |
| [#12 Recette finale, README et version 1.0.0](https://github.com/yanis928/esilv-marketpulse-g02-t0619/issues/12) | Yanis | Victor |
| [#13 Filtre de période](https://github.com/yanis928/esilv-marketpulse-g02-t0619/issues/13) | Yanis | Stéphane |
| [#28 Amélioration du design](https://github.com/yanis928/esilv-marketpulse-g02-t0619/issues/28) | Yanis | Victor |

## 9. Lancement et tests

- **Lancement :** `python -m src.app.main`.
- **Tests :** `pytest -q`, sans accès réseau, avec des données fictives.
- **Qualité :** `ruff check .` et `ruff format --check .`.
- **CI :** GitHub Actions lance ces contrôles sur chaque pull request et à chaque push sur `main`.

## 10. Risques et limites

| Risque | Réponse prévue |
|---|---|
| Panne de Yahoo Finance | Message d'erreur clair, sans bascule automatique. Le mode échantillon peut être choisi avec `MARKETPULSE_SAMPLE=1` |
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
