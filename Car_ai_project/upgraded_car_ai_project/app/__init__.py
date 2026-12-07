
from flask import Flask
import sqlite3
import os
from .routes import main
from .auth import auth

BASE_DIR = os.path.dirname(os.path.dirname(__file__))

def create_app():
    template_folder = os.path.join(BASE_DIR, "templates")
    app = Flask(__name__, template_folder=template_folder)
    app.secret_key = "supersecretkey"

    db_path = os.path.join(BASE_DIR, "app", "models.db")
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    conn.commit()
    conn.close()

    app.register_blueprint(main)
    app.register_blueprint(auth)

    return app
