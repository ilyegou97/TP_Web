import sqlite3

connection = sqlite3.connect("pokedex.db")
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

connection.commit()
connection.close()

print("Base de données créée avec succès.")
