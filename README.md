# MarketPulse : deux instruments face à leur indice

Application Python qui récupère, aligne et compare deux instruments financiers
et un indice de référence sur un an, puis affiche les résultats dans un
dashboard Dash.

Projet final du module Python, Git et Linux (ESILV A4, groupe IF5, équipe T02).

- Cahier des charges : [docs/PROJECT_SCOPE.md](docs/PROJECT_SCOPE.md)
- Contrat de données : [docs/DATA_CONTRACT.md](docs/DATA_CONTRACT.md)

## Univers

| Rôle | Nom | Ticker Yahoo |
|---|---|---|
| Indice | NASDAQ Composite | `^IXIC` |
| Instrument A | Microsoft | `MSFT` |
| Instrument B | NVIDIA | `NVDA` |

Période : du 1er décembre 2025 au 1er décembre 2026, en données quotidiennes. Les
tickers et les dates se règlent dans `src/config.py`.

## Installation

```bash
git clone https://github.com/Mayssa777/esilv-marketpulse-if5-t02.git
cd esilv-marketpulse-if5-t02
python -m pip install -r requirements.txt
```

## Lancement

À compléter (issue #12).

## Tests et contrôles qualité

```bash
./scripts/check.sh
```

Lance `ruff check .`, `ruff format --check .` et `pytest -q`, comme la CI.
Les tests n'utilisent que des données locales : aucun accès réseau.

## Source des données

- **Yahoo Finance**, avec la bibliothèque `yfinance` : clôtures ajustées (`Adj Close`),
  téléchargées à chaque lancement.
- **Données d'exemple** : `data/sample/prices_sample.csv`, des valeurs fictives sur
  quelques jours, pour les tests, l'option `--sample` et le repli si Yahoo ne répond
  pas. La source utilisée est toujours affichée sur la page.

## Hypothèses financières

À compléter (issue #14).

## Limites connues

- **Dividendes** : l'indice `^IXIC` est un indice de prix, hors dividendes, alors que la
  clôture ajustée des actions les inclut. L'écart face à l'indice est donc légèrement
  favorable aux actions.
- **Poids dans l'indice** : Microsoft et NVIDIA font partie du NASDAQ Composite. Leurs
  mouvements font aussi bouger la référence, ce qui réduit l'écart mesuré.
- **Yahoo Finance** : service gratuit, sans garantie de disponibilité. Les clôtures
  ajustées peuvent être recalculées après un dividende ou une division d'actions, donc
  les résultats peuvent varier légèrement d'un lancement à l'autre.
- **Données d'exemple** : elles couvrent moins d'un mois, donc toutes les périodes
  proposées affichent alors les mêmes dates.
- **Période fixe** : les cours postérieurs au 1er décembre 2026 ne sont pas chargés.

## Équipe

| Membre | GitHub | Rôle |
|---|---|---|
| Pierre-Lormel Riche | @vspilou | coordination, fondations, CI, version finale |
| Mael Tremblay | @MaelTremblay1 | sources de données (Yahoo, hors ligne) |
| Boris Danailov | @boris94300 | analytics |
| Ahmed | @ahmedben4 | alignement, qualité des données, test de bout en bout |
| Mayssa Bensaad | @Mayssa777 | dashboard et lancement |
