## Semaine 1 — Socle du dépôt (tag v0.1.0)
- **Livré** : dépôt ShopFloorPilot démarrable en une commande (Postgres + pgvector, SeaweedFS S3), générateur de données industrielles déterministe (3 usines, option `--months`), qualité à trois niveaux (pre-commit, `make check`, CI) et `main` protégée.
- **Appris** : WSL2 et Docker, Git par branches et pull requests, ruff et mypy strict ; reproductibilité (graine, `uv.lock`, versions figées) ; un générateur aléatoire partagé peut coupler des tables entre elles.
- **Suite** : semaine 2, ingestion idempotente (upsert sur clés naturelles, zone de rejets, chargement incrémental mois par mois).
