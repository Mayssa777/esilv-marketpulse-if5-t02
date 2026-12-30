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
| Indice | à compléter après validation | |
| Instrument A | à compléter après validation | |
| Instrument B | à compléter après validation | |

## Installation

Il faut Python 3.12 et un terminal Linux (ou un Codespace).

```bash
git clone https://github.com/Mayssa777/esilv-marketpulse-if5-t02.git
cd esilv-marketpulse-if5-t02
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Lancement

```bash
./scripts/run.sh            # cours Yahoo Finance
./scripts/run.sh --sample   # données d'exemple, sans réseau
```

Ouvrir ensuite <http://127.0.0.1:8050> dans le navigateur. Dans un Codespace,
ouvrir le port 8050 depuis l'onglet « Ports ». `Ctrl+C` arrête l'application.

Si Yahoo Finance ne répond pas, l'application passe aux données d'exemple et
l'affiche sur la page.

Capture du dashboard avec les données d'exemple :

![Dashboard MarketPulse avec les données d'exemple](docs/dashboard.png)

## Tests et contrôles qualité

```bash
./scripts/check.sh
```

Lance `ruff check .`, `ruff format --check .` et `pytest -q`, comme la CI.
Les tests n'utilisent que des données locales : aucun accès réseau.

## Source des données

À compléter (issues #5 et #6).

## Hypothèses financières

À compléter (issue #14).

## Limites connues

À compléter (issue #13).

## Équipe

| Membre | GitHub | Rôle |
|---|---|---|
| Pierre-Lormel Riche | @vspilou | coordination, fondations, CI, version finale |
| Mael Tremblay | @MaelTremblay1 | sources de données (Yahoo, hors ligne) |
| Boris Danailov | @boris94300 | analytics |
| Ahmed | @ahmedben4 | alignement, qualité des données, test de bout en bout |
| Mayssa Bensaad | @Mayssa777 | dashboard et lancement |
