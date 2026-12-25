# Projet fil rouge DevOps

## Objectif
Application web simple (créer un compte, se connecter, modifier son profil), support des modules DevOps.

## Composants
- `frontend/` : HTML, CSS, JavaScript
- `backend/` : API Python (Flask)
- `database/` : SQLite
- `docs/` : [architecture](docs/architecture.md)

## Arborescence
```
├── frontend/   index.html, style.css, app.js, README.md
├── backend/    app.py, requirements.txt, README.md
├── database/   schema.sql, README.md
├── docs/       architecture.md
├── .gitignore
└── README.md
```

## Lancer l’application
```bash
cd backend
python -m venv .venv
source .venv/bin/activate    # Windows : .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Puis ouvrir http://localhost:5000

## État actuel
Version 1 : inscription, connexion et modification du profil fonctionnelles en local.

## Docker

```bash
docker build -t fil-rouge .
docker run -p 5000:5000 -v fil-rouge-data:/data fil-rouge
```
