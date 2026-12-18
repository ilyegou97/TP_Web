from db.database import get_connection

def get_pokeball_by_id(ball_id):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM balls WHERE id = ?", (ball_id,))
    ball = cursor.fetchone()
    connection.close()
    return ball
ins