import sqlite3

from core.config import DATABASE_PATH


# Ouvrir la connexion à la base pokedex.db
def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection
