import sqlite3

from core.config import DATABASE_PATH

connection = sqlite3.connect(DATABASE_PATH)
cursor = connection.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS pokemon (
        number INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        name_fr TEXT NOT NULL,
        types TEXT NOT NULL,
        image_url TEXT NOT NULL,
        height INTEGER NOT NULL,
        weight INTEGER NOT NULL,
        evolves_from_number INTEGER,
        evolves_from_name TEXT
    )
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS pokemon_types (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        name_fr TEXT NOT NULL
    )
""")

# Question 20.1 : table pivot des évolutions. Une ligne = "from_number évolue en to_number".
#   Bulbizarre : (1, 2) et (2, 3)          Évoli : (133, 134), (133, 135), (133, 136)
# Les deux Pokémon peuvent ne pas encore être enregistrés dans la table pokemon.
# UNIQUE : SQLite refuse d'enregistrer deux fois la même relation (pas de doublon).
cursor.execute("""
    CREATE TABLE IF NOT EXISTS pokemon_evolutions (
        from_number INTEGER NOT NULL,
        to_number INTEGER NOT NULL,
        UNIQUE (from_number, to_number)
    )
""")

# Ancienne version de la table (nom "evolutions", 4 colonnes) : remplacée par pokemon_evolutions
cursor.execute("DROP TABLE IF EXISTS evolutions")

# Question 21.2 : les attaques et la table pivot Pokémon <-> attaque
cursor.execute("""
    CREATE TABLE IF NOT EXISTS attacks (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        name_fr TEXT NOT NULL,
        type TEXT NOT NULL,
        power INTEGER,
        accuracy INTEGER,
        pp INTEGER
    )
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS pokemon_attacks (
        pokemon_id INTEGER NOT NULL,
        attack_id INTEGER NOT NULL
    )
""")

# Question 22.1 : table des Balls de première génération
cursor.execute("""
    CREATE TABLE IF NOT EXISTS balls (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        name_fr TEXT NOT NULL,
        purchase_price INTEGER NOT NULL,
        sell_price INTEGER NOT NULL
    )
""")

connection.commit()
connection.close()

print("Base de données créée avec succès.")
