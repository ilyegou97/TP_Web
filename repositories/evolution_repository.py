from db.database import get_connection


# ÉCRIRE les relations d'évolution d'une chaîne dans la table pivot
# INSERT OR IGNORE : scanner Herbizarre après Bulbizarre renvoie la même chaîne ;
# la contrainte UNIQUE refuse les relations déjà présentes et OR IGNORE évite l'erreur
def save_evolutions(evolutions):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.executemany(
        "INSERT OR IGNORE INTO pokemon_evolutions (from_number, to_number) VALUES (?, ?)",
        [(e["from_number"], e["to_number"]) for e in evolutions],
    )
    connection.commit()
    connection.close()


# LIRE la relation qui mène à ce Pokémon (son évolution précédente), None s'il n'en a pas
def get_evolution_to(number):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM pokemon_evolutions WHERE to_number = ?", (number,))
    row = cursor.fetchone()
    connection.close()
    return row


# LIRE les relations qui partent de ce Pokémon (ses évolutions directes, 0, 1 ou plusieurs)
def get_evolutions_from(number):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM pokemon_evolutions WHERE from_number = ? ORDER BY to_number", (number,))
    rows = cursor.fetchall()
    connection.close()
    return rows
