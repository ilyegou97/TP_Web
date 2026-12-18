from db.database import get_connection


# LIRE une Ball à partir de son identifiant (None si elle n'est pas encore enregistrée)
def get_pokeball_by_id(ball_id):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM balls WHERE id = ?", (ball_id,))
    ball = cursor.fetchone()
    connection.close()
    return ball


# LIRE toutes les Balls enregistrées
def get_all_pokeballs():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM balls ORDER BY id")
    balls = cursor.fetchall()
    connection.close()
    return balls


# ÉCRIRE (ajouter) une Ball
def save_pokeball(ball):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        "INSERT INTO balls (id, name, name_fr, purchase_price, sell_price) VALUES (?, ?, ?, ?, ?)",
        (ball["id"], ball["name"], ball["name_fr"], ball["purchase_price"], ball["sell_price"]),
    )
    connection.commit()
    connection.close()
