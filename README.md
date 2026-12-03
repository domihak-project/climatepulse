# Climate Pulse

Plateforme de données qui collecte la qualité de l'air (Airparif) et la météo (Open-Meteo) en Île-de-France, puis les modélise pour répondre à des questions d'analyse.

> **Question métier :** la qualité de l'air en Île-de-France est-elle corrélée à la météo ?

## Stack

| Brique | Outil |
|---|---|
| Ingestion | Python, [dlt](https://dlthub.com/) |
| Stockage | DuckDB (fichiers Parquet à venir) |
| Transformation | dbt (adaptateur DuckDB), à venir |
| Analyse / visualisation | à choisir (Evidence, Streamlit ou notebook) |
| Qualité & monitoring | dbt tests, logs, à compléter |

## Architecture

```mermaid
flowchart LR
    A("Airparif API<br/>Indices de qualité de l'air") --> B("Ingestion<br/>Python & dlt")
    C("Open-Meteo API<br/>Météo horaire") --> B
    B --> D[("Warehouse DuckDB<br/>schéma raw")]
    D --> E("dbt<br/>staging → intermediate → marts")
    E --> F("Analyse & visualisation")
```

## Sources de données

- **Airparif** : indices de qualité de l'air par commune (jour et lendemain), endpoint `/indices/prevision/commune`. Accès par clé d'API transmise dans l'en-tête `X-Api-Key`. Demande de clé sur [airparif.fr](https://www.airparif.fr/interface-de-programmation-applicative).
- **Open-Meteo** : température, humidité, vent et précipitations, par heure.
  - Endpoint `forecast` : prévisions récentes (utilisé aujourd'hui).
  - Endpoint `archive` : historique, nécessaire pour l'analyse (à venir).

> **Limites connues**
> - L'endpoint Airparif ne renvoie que des qualificatifs (« Bon », « Moyen », « Dégradé »…) pour aujourd'hui et demain, pas d'historique ni de concentrations.
> - Les concentrations horaires passent par l'endpoint Horair (`/horair/historique`), et l'historique par l'Open Data Airparif. Ces sources restent à intégrer.

## Structure du projet

```
climatepulse/
├── ingestion/
│   ├── .dlt/
│   │   └── secrets.toml      # Clé d'API (non versionné)
│   ├── sources.py            # Ressources dlt : Airparif, Open-Meteo
│   ├── run_pipeline.py       # Point d'entrée de l'ingestion
│   └── explore_atmo.py       # Script d'exploration (temporaire)
├── data/                     # Warehouse DuckDB (non versionné)
├── requirements.txt          # Dépendances Python (à créer)
└── README.md
```

## Installation

Prérequis : Python 3.12.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Créez le fichier `ingestion/.dlt/secrets.toml` (ne jamais le committer) :

```toml
[sources]
airparif_api_key = "VOTRE_CLE_AIRPARIF"
```

> dlt lit les secrets dans le dossier `.dlt/` du répertoire **courant**. Le fichier doit donc être dans `ingestion/.dlt/`, et le pipeline doit être lancé depuis `ingestion/`.

## Lancer l'ingestion

```bash
cd ingestion
python run_pipeline.py
```

Les données sont chargées dans `data/warehouse.duckdb`, schéma `raw`, tables `indices_airparif` et `meteo_horaire`.

Pour vérifier le contenu :

```bash
python -c "import duckdb; print(duckdb.connect('../data/warehouse.duckdb').sql('show all tables'))"
```

## Feuille de route

### Phase 0 : assainir le dépôt
- [x] Remplacer la source AtmoFrance (instable, login horaire) par l'API Airparif à clé fixe
- [x] Corriger le chemin de la base DuckDB (ancré sur le script)
- [x] Déplacer les secrets dans `ingestion/.dlt/secrets.toml`
- [x] Créer `requirements.txt`
- [ ] Premier chargement réussi de bout en bout

### Phase 1 : ingestion fiable
- [ ] Charger l'historique Open-Meteo (endpoint `archive`) sur 3 à 5 ans
- [ ] Intégrer un historique des indices Airparif (Open Data ou GeoServer)
- [ ] Ajouter les concentrations horaires (endpoint Horair)
- [ ] Paramétrer les zones (communes ou stations) dans un fichier YAML
- [ ] Remplacer le timestamp texte par un timestamp typé en Europe/Paris
- [ ] Vérifier que le rechargement est idempotent

### Phase 2 : transformation avec dbt
- [ ] Créer le projet dbt
- [ ] Couche `staging` : typage, renommage, fuseau horaire
- [ ] Couche `intermediate` : jointure heure × zone
- [ ] Couche `marts` : `fct_qualite_air_meteo_horaire`, `dim_zone`
- [ ] Tests dbt : unicité, non-null, valeurs plausibles, relations
- [ ] Documentation via `dbt docs generate`

### Phase 3 : analyse et restitution
- [ ] Analyser les corrélations (Pearson, Spearman) et les décalages temporels
- [ ] Étudier l'effet du vent et des précipitations sur PM2.5, PM10, NO2 et O3
- [ ] Produire une visualisation avec 3 à 5 graphiques clés
- [ ] Ajouter une section « Résultats » avec les conclusions et limites

### Phase 4 : industrialisation
- [ ] Planifier l'exécution (GitHub Actions ou cron)
- [ ] Tests unitaires Python avec mock des API
- [ ] Linting et pre-commit (ruff)
- [ ] Monitoring : lignes chargées, fraîcheur des données, échecs dbt
- [ ] Badge CI dans le README
