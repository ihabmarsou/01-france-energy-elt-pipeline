# ⚡ Pipeline ELT Énergie France (ODRÉ / RTE)

Pipeline d'ingénierie des données de bout en bout collectant, normalisant et historisant les données du système énergétique français (électricité, gaz, météorologie régionale et capacités installées) depuis les API Open Data Réseaux Énergies (**ODRÉ**).

Le projet implémente une **architecture Médaillon** (`Bronze` $\rightarrow$ `Silver` $\rightarrow$ `Gold`) sur **PostgreSQL** conteneurisé, orchestrée en Python avec **uv** et **SQLAlchemy**.

---

## 🏗️ Architecture & Flux de données

```text
  APIs REST ODRÉ (5 sources)
         │
         ▼
┌─────────────────────────────────────────────────────────────┐
│ 1. COUCHE BRONZE (Extraction & Archivage brut)              │
│    • Sauvegarde des payloads JSON bruts (data/bronze/)      │
│    • Insertion Append-Only dans PostgreSQL (schéma bronze)  │
│    • Traçabilité par snapshot (extraction_id + loaded_at)   │
└─────────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────┐
│ 2. COUCHE SILVER (Nettoyage, Typage & Déduplication)        │
│    • Filtrage sur le dernier snapshot (latest_snapshot)     │
│    • Typage strict (TIMESTAMPTZ, NUMERIC, DATE, TIME)       │
│    • Nettoyage des anomalies ("NC" -> NULL, virgules FR)    │
│    • Chargement idempotent via UPSERT (ON CONFLICT)         │
└─────────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────┐
│ 3. COUCHE GOLD (Modélisation analytique — En cours)         │
│    • Modèle en étoile (Tables de faits & dimensions)        │
│    • Conversion puissance (MW) -> énergie (MWh)             │
│    • KPIs croisés : mix électrique, météo, facteur de charge│
└─────────────────────────────────────────────────────────────┘
```

---

## 📊 Sources de données ingérées

Toutes les données proviennent du portail **ODRÉ** (API Explore v2.1) :

| Source API | Table Silver | Grain temporel | Grain géographique | Unité & Nature |
| :--- | :--- | :--- | :--- | :--- |
| `eco2mix-national-tr` | `silver.eco2mix_national` | **15 min** | France (national) | **MW** (puissance) & **g/kWh** ($CO_2$) |
| `eco2mix-regional-tr` | `silver.eco2mix_regional` | **15 min** | Région (12 régions*) | **MW** (mix & consommation locale) |
| `consommation-quotidienne-brute` | `silver.conso_quotidienne_brute` | **30 min** | France (national) | **MW** (gaz GRTgaz/Teréga + élec RTE) |
| `temperature-quotidienne-regionale` | `silver.temperatures_regionales` | **1 jour** | Région (13 régions) | **°C** ($T_{min}$, $T_{max}$, $T_{moy}$) |
| `parc-prod-par-filiere` | `silver.parc_production` | **1 an** | France (national) | **MW** (capacité maximale installée) |

*\*France métropolitaine continentale (hors Corse).*

---

## ⚙️ Choix d'ingénierie & Bonnes pratiques

* **Immutabilité & Rejouabilité (Bronze) :** Chaque exécution génère un `extraction_id` (UUID) unique et archive les réponses JSON horodatées sur disque (`data/bronze/`) avant l'insertion en base. En cas d'erreur de transformation, la couche Silver peut être reconstruite sans rappeler les API.
* **Idempotence (Silver) :** Les scripts SQL utilisent `SELECT DISTINCT ON` couplé à `INSERT ... ON CONFLICT DO UPDATE`. Relancer le pipeline plusieurs fois sur les mêmes données ne crée aucun doublon et met à jour les valeurs révisées par RTE (données temps réel $\rightarrow$ consolidées).
* **Qualité des données :** Gestion native des spécificités des API publiques françaises (chaînes `"NC"` converties en `NULL`, séparateurs décimaux `,` convertis en `.`, parsing explicite des dates `DD/MM/YYYY`).
* **Séparation des responsabilités :** Ingestion Python légère (`requests` + `pandas`) pour l'extraction, et transformations SQL exécutées directement au plus près des données dans PostgreSQL.

---

## 📁 Structure du projet

```text
01-data-engineering-etl/
├── .github/                  # Workflows CI/CD
├── data/                     # Stockage local des fichiers par couche
│   ├── bronze/               # Archives JSON brutes classées par source API
│   ├── silver/
│   └── gold/
├── elt/                      # Code source du pipeline ELT
│   ├── bronze/
│   │   └── ingest_api.py     # Extraction API, archivage JSON & chargement Bronze
│   ├── silver/
│   │   ├── run_silver.py     # Exécuteur séquentiel des scripts SQL Silver
│   │   └── sql/              # Scripts DDL + UPSERT (01 à 05)
│   └── gold/                 # Modélisation dimensionnelle (à venir)
├── sql/
│   └── init.sql              # Initialisation des schémas PostgreSQL (bronze, silver, gold)
├── tests/
│   ├── unit/                 # Tests unitaires
│   └── integration/          # Tests d'intégration base de données
├── utils/
│   ├── config.py             # Chargement des variables d'environnement et chemins
│   └── db.py                 # Création de l'engine SQLAlchemy
├── docker-compose.yml        # Conteneur PostgreSQL
├── main.py                   # Point d'entrée unique du pipeline (Bronze -> Silver)
├── pyproject.toml            # Dépendances et configuration du projet (uv)
└── .env.example              # Modèle des variables d'environnement
```

---

## 🚀 Installation et exécution

### 1. Prérequis
* [Docker](https://www.docker.com/) & Docker Compose
* Python 3.12+ et [uv](https://docs.astral.sh/uv/)

### 2. Configuration de l'environnement
Copier le fichier d'exemple et renseigner les paramètres de connexion PostgreSQL :

```bash
cp .env.example .env
```

Variables attendues dans `.env` :
```env
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=energy_dw
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
```

### 3. Démarrer PostgreSQL et installer les dépendances
```bash
# Lancer le conteneur PostgreSQL (exécute automatiquement sql/init.sql au premier démarrage)
docker compose up -d

# Installer l'environnement Python isolé avec uv
uv sync
```

### 4. Exécuter le pipeline
```bash
# Exécution complète : Extraction API (Bronze) -> Nettoyage & Upsert (Silver)
uv run python main.py
```

Il est également possible d'exécuter chaque couche indépendamment :
```bash
uv run python -m elt.bronze.ingest_api
uv run python -m elt.silver.run_silver
```

---

## 🗺️ Feuille de route (Roadmap)

- [x] Infrastructure PostgreSQL sous Docker & initialisation des schémas (`sql/init.sql`)
- [x] Couche Bronze : ingestion des 5 API ODRÉ, archivage JSON et traçabilité par `extraction_id`
- [x] Couche Silver : typage, déduplication, nettoyage des anomalies et `UPSERT` idempotent
- [x] Orchestration de bout en bout via `main.py`
- [ ] **Couche Gold :** modélisation en étoile (`dim_temps`, `dim_region`, tables de faits), intégration temporelle des puissances instantanées (**MW $\rightarrow$ MWh**) et calcul du facteur de charge par filière
- [ ] **Qualité & CI :** ajout des tests unitaires et d'intégration (`pytest`) dans `tests/` et automatisation via GitHub Actions