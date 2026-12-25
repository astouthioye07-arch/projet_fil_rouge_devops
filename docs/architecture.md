# Architecture

## Composants
| Composant | Technologie | Rôle |
|---|---|---|
| Frontend | HTML, CSS, JavaScript | Formulaires et affichage dans le navigateur |
| Backend | Python, Flask | Validation, authentification, API REST |
| Base de données | SQLite | Stockage des comptes et des profils |

## Interactions
```mermaid
flowchart LR
  N[Navigateur / Frontend] -->|HTTP + JSON| B[Backend Flask]
  B -->|SQL paramétré| D[(SQLite)]
```

1. **Inscription** : `POST /api/register`. Le backend valide les champs, hache le mot de passe et enregistre le compte.
2. **Connexion** : `POST /api/login`. Le backend vérifie le mot de passe et renvoie un jeton signé, valable 1 heure.
3. **Profil** : `GET` et `PUT /api/profile` avec l’en-tête `Authorization: Bearer <jeton>`.

Le frontend n’accède jamais directement à la base de données.

## Sécurité
Les mots de passe sont hachés et la clé de signature vient de la variable `SECRET_KEY` (ou est générée au démarrage).
