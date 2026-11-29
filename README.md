# MedInfo Social

Community manager privé pour MedInfo AI, indépendant du site médical. Objectif : gérer les publications et les interactions via ChatGPT/Claude, sans Buffer.

## V0.1 : socle exécutable en simulation
Python 3.11+, SQLite, aucun compte réseau ni jeton requis. Les publications simulées ne sont jamais envoyées à un réseau.
```sh
python -m unittest discover -s tests -v
python -m social.cli init
python -m social.cli asset "La galère" video-01.mp4
python -m social.cli list
python -m venv .venv
# Activer le venv, puis :
pip install -r requirements-mcp.txt
python -m social.mcp_server
```
Le serveur MCP local utilise stdio (Claude Desktop/Code ou client compatible). Ne pas l'exposer sur Internet. Pour ChatGPT : transport HTTP distant et OAuth à implémenter et vérifier selon le forfait. Un assistant peut créer des brouillons et consulter le calendrier ; seul l'opérateur local approuve les brouillons. Voir `docs/ROADMAP.md`.

## Sécurité
- Base dédiée hors du site médical. Aucun accès aux patients, à la base principale ou aux secrets MedInfo AI.
- Simulation uniquement : pas de publication réelle, de lecture réseau ou de génération de réponse à partir de commentaires réels.
- Arrêt général, validation humaine, journal, déduplication et transactions SQLite.
- Les chemins vidéo enregistrés sont des références locales, pas un upload. Les fichiers ne sont pas lus par le MCP.
- Ne jamais commiter les jetons OAuth, vidéos ou données d'utilisateurs.

## Exécution du worker
`python -m social.cli tick` traite les publications approuvées arrivées à échéance, en simulation. Un cron pourra l'appeler périodiquement après recette. Ne pas désactiver Buffer avant comparaison des files et migration.
