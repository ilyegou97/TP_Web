from db.database import get_connection


# LIRE une attaque à partir de son identifiant (None si elle n'est pas encore enregistrée)
def get_attack_by_id(attack_id):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM attacks WHERE id = ?", (attack_id,))
    attack = cursor.fetchone()
    connection.close()
    return attack


# ÉCRIRE (ajouter) une attaque
def save_attack(attack):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        "INSERT INTO attacks (id, name, name_fr, type, power, accuracy, pp) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (attack["id"], attack["name"], attack["name_fr"], attack["type"],
         attack["power"], attack["accuracy"], attack["pp"]),
    )
    connection.commit()
    connection.close()


# ÉCRIRE le lien "ce Pokémon peut apprendre cette attaque"
def save_pokemon_attack(pokemon_id, attack_id):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        "INSERT INTO pokemon_attacks (pokemon_id, attack_id) VALUES (?, ?)",
        (pokemon_id, attack_id),
    )
    connection.commit()
    connection.close()

