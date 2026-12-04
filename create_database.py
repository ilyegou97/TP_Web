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

# Relations d'évolution (question 20) : "from_number évolue en to_number".
# Les deux Pokémon peuvent ne pas encore être enregistrés dans la table pokemon.
cursor.execute("""
    CREATE TABLE IF NOT EXISTS evolutions (
        from_number INTEGER NOT NULL,
        from_name TEXT NOT NULL,
        to_number INTEGER NOT NULL,
        to_name TEXT NOT NULL,
        PRIMARY KEY (from_number, to_number)
    )
""")

connection.commit()
connection.close()

print("Base de données créée avec succès.")
