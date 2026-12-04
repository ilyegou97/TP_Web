from db.database import get_connection


# ÉCRIRE les relations d'évolution d'une chaîne
# INSERT OR IGNORE : scanner Herbizarre après Bulbizarre renvoie la même chaîne, sans créer de doublon
def save_evolutions(evolutions):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.executemany(
        """
        INSERT OR IGNORE INTO evolutions (from_number, from_name, to_number, to_name)
        VALUES (?, ?, ?, ?)
        """,
        [(e["from_number"], e["from_name"], e["to_number"], e["to_name"]) for e in evolutions],
    )
    connection.commit()
    connection.close()
