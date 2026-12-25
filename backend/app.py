import os
import secrets
import sqlite3
from pathlib import Path

from flask import Flask, g, jsonify, request
from itsdangerous import BadSignature, URLSafeTimedSerializer
from werkzeug.security import check_password_hash, generate_password_hash

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = os.environ.get("DB_PATH", ROOT / "database" / "app.db")

app = Flask(__name__, static_folder=str(ROOT / "frontend"), static_url_path="")
# Aucun secret dans le code : variable d'environnement, sinon clé temporaire.
signer = URLSafeTimedSerializer(os.environ.get("SECRET_KEY") or secrets.token_hex(32))


def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_):
    if "db" in g:
        g.db.close()


def init_db():
    con = sqlite3.connect(DB_PATH)
    con.executescript((ROOT / "database" / "schema.sql").read_text(encoding="utf-8"))
    con.close()


def body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return {}
    return {k: v for k, v in data.items() if isinstance(v, str)}


def error(message, code):
    return jsonify(error=message), code


def current_user_id():
    token = request.headers.get("Authorization", "").removeprefix("Bearer ")
    try:
        return signer.loads(token, max_age=3600)
    except BadSignature:
        return None


@app.get("/")
def index():
    return app.send_static_file("index.html")


@app.post("/api/register")
def register():
    data = body()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    name = data.get("name", "").strip()
    if "@" not in email or len(password) < 8 or not name:
        return error("Nom, e-mail valide et mot de passe de 8 caractères requis.", 400)
    try:
        with db() as con:
            con.execute(
                "INSERT INTO users (email, password_hash, name) VALUES (?, ?, ?)",
                (email, generate_password_hash(password), name),
            )
    except sqlite3.IntegrityError:
        return error("Un compte existe déjà avec cet e-mail.", 409)
    return jsonify(message="Compte créé."), 201


@app.post("/api/login")
def login():
    data = body()
    user = db().execute(
        "SELECT * FROM users WHERE email = ?", (data.get("email", "").strip().lower(),)
    ).fetchone()
    if not user or not check_password_hash(user["password_hash"], data.get("password", "")):
        return error("E-mail ou mot de passe incorrect.", 401)
    return jsonify(token=signer.dumps(user["id"]))


@app.route("/api/profile", methods=["GET", "PUT"])
def profile():
    user_id = current_user_id()
    if user_id is None:
        return error("Veuillez vous connecter.", 401)
    if request.method == "PUT":
        data = body()
        name = data.get("name", "").strip()
        if not name:
            return error("Le nom est obligatoire.", 400)
        with db() as con:
            con.execute(
                "UPDATE users SET name = ?, bio = ? WHERE id = ?",
                (name, data.get("bio", "").strip(), user_id),
            )
    user = db().execute(
        "SELECT email, name, bio FROM users WHERE id = ?", (user_id,)
    ).fetchone()
    return jsonify(dict(user)) if user else error("Compte introuvable.", 404)


init_db()

if __name__ == "__main__":
    app.run(port=5000)
