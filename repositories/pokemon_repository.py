import json

from db.database import get_connection


# LIRE un Pokémon à partir de son numéro
def get_pokemon_by_number(number):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM pokemon WHERE number = ?", (number,))
    pokemon = cursor.fetchone()  
    connection.close()
    return pokemon


# LIRE tous les Pokémon enregistrés, triés par numéro
def get_all_pokemons():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM pokemon ORDER BY number")
    pokemons = cursor.fetchall()
    connection.close()
    return pokemons


# ÉCRIRE (ajouter) un nouveau Pokémon dans la base
def save_pokemon(pokemon):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        """
        INSERT INTO pokemon (number, name, name_fr, types, image_url, height, weight, evolves_from_number, evolves_from_name)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            pokemon["number"],
            pokemon["name"],
            pokemon["name_fr"],
            json.dumps(pokemon["types"], ensure_ascii=False),  
            pokemon["image_url"],
            pokemon["height"],
            pokemon["weight"],
            pokemon["evolves_from_number"],
            pokemon["evolves_from_name"],
        ),
    )
    connection.commit()
    connection.close()


# COMPTER les Pokémon enregistrés
def count_pokemons():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT COUNT(*) FROM pokemon")
    count = cursor.fetchone()[0]
    connection.close()
    return count


# RECORD : le Pokémon le plus grand (None si la base est vide)
def get_tallest():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT number, name_fr, height FROM pokemon ORDER BY height DESC LIMIT 1")
    pokemon = cursor.fetchone()
    connection.close()
    return pokemon


# RECORD : le Pokémon le plus lourd
def get_heaviest():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT number, name_fr, weight FROM pokemon ORDER BY weight DESC LIMIT 1")
    pokemon = cursor.fetchone()
    connection.close()
    return pokemon


# RECORD : le Pokémon avec le plus grand numéro
def get_highest_number():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT number, name_fr FROM pokemon ORDER BY number DESC LIMIT 1")
    pokemon = cursor.fetchone()
    connection.close()
    return pokemon


# RECHERCHER des Pokémon selon plusieurs critères (tous facultatifs)
def search_pokemons(name, type, min_height, max_height, min_weight, max_weight):
    query = "SELECT * FROM pokemon WHERE 1 = 1"
    params = []

    if name is not None:
        query += " AND name_fr LIKE ?"
        params.append(f"%{name}%")

    if type is not None:
        query += " AND types LIKE ?"
        params.append(f'%"{type}"%')

    if min_height is not None:
        query += " AND height >= ?"
        params.append(min_height)

    if max_height is not None:
        query += " AND height <= ?"
        params.append(max_height)

    if min_weight is not None:
        query += " AND weight >= ?"
        params.append(min_weight * 1000)

    if max_weight is not None:
        query += " AND weight <= ?"
        params.append(max_weight * 1000)

    query += " ORDER BY number"   # résultats dans l'ordre du Pokédex

    print("REQUÊTE :", query)
    print("VALEURS :", params)

    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(query, params)
    pokemons = cursor.fetchall()   # fetchall : plusieurs lignes (fetchone n'en donne qu'une)
    connection.close()
    print("NOMBRE DE RÉSULTATS :", len(pokemons))
    return pokemons

