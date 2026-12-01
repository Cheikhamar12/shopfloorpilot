# ADR 0001 — Socle du dépôt : stockage local et outillage

- **Date** : 2026-11-30
- **Statut** : acceptée

## Contexte
ShopFloorPilot doit démarrer en une commande (`make up`), sans compte cloud, tout en
préfigurant l'architecture cible : un entrepôt SQL, de la recherche plein texte et
vectorielle (RAG, semaine 5), et un stockage objet S3 pour les fichiers bruts (ingestion,
semaine 2). Je travaille seul, sous Windows (WSL2), 12 à 15 h par semaine : chaque brique
doit rester simple à opérer.

Incident en semaine 1 : l'image `minio/minio` n'est plus disponible sur Docker Hub
(`pull access denied`), MinIO ayant cessé de distribuer ses images communautaires.

## Options envisagées

### 1. Base de données
- **Postgres + pgvector** : une seule base pour le SQL, le plein texte et les vecteurs ;
  transactions, contrôle d'accès par ligne (row-level security, semaine 8). Moins de
  fonctions avancées de recherche vectorielle qu'une base dédiée.
- **Base vectorielle dédiée (Qdrant, Weaviate) + Postgres** : meilleures performances à très
  grande échelle, mais un service de plus à déployer, synchroniser et sécuriser.

### 2. Stockage objet
- **MinIO** : standard de fait, mais images retirées : plus maintenable.
- **SeaweedFS** : Apache 2.0, actif, un seul conteneur (`weed mini`), API S3.
- **Garage** : léger, mais mise en place plus longue (configuration et topologie).
- **Pas de stockage objet** : plus simple, mais s'éloigne de l'architecture cible.

### 3. Outillage Python
- **uv + ruff + mypy strict** : uv gère Python, l'environnement et un fichier de verrouillage
  (`uv.lock`) ; ruff remplace black, isort et flake8 en un seul outil très rapide ; mypy
  strict impose les annotations et la gestion des `None`.
- **Poetry + black + isort + flake8** : éprouvé, mais quatre outils à configurer et plus lent.

## Décision
- **Postgres 17 + pgvector** : à l'échelle du projet (quelques milliers de documents), une base
  unique suffit et réduit fortement la complexité d'exploitation.
- **SeaweedFS** (`chrislusf/seaweedfs:4.55`), utilisé **uniquement via l'API S3 standard**.
- **uv + ruff + mypy strict**, appliqués à trois niveaux : pre-commit, `make check`, et la CI
  GitHub Actions ; `main` est protégée (pull request obligatoire, 3 jobs verts requis).

## Conséquences
- Le code ne dépend que de l'API S3 : passer à AWS S3 ou Azure Blob (semaine 10) ne demandera
  qu'un changement de `S3_ENDPOINT` et d'identifiants.
- Images Docker figées (`pgvector/pgvector:pg17`, `chrislusf/seaweedfs:4.55`) : une mise à
  jour devient un choix explicite, pas une surprise.
- À surveiller : si le volume de vecteurs dépassait plusieurs millions, réévaluer une base
  vectorielle dédiée.
- mypy strict ralentit un peu l'écriture, mais attrape tôt les erreurs sur les valeurs
  absentes (par exemple les commandes non livrées).
- Leçon de l'incident MinIO : figer les versions et prévoir une alternative pour chaque
  dépendance externe.
