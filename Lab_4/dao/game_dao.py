import mysql.connector
from config import db_config
from models.dto import GameDTO

class GameDAO:
    def __init__(self):
        self.db_config = db_config

    def _get_connection(self):
        return mysql.connector.connect(**self.db_config)

    def get_all_games(self):
        conn = self._get_connection()
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT g.*, p.name as publisher_name 
            FROM Game g 
            LEFT JOIN Publisher p ON g.publisher_id = p.publisher_id
        """
        cursor.execute(query)
        result = cursor.fetchall()
        cursor.close()
        conn.close()
        
        games = []
        for row in result:
            games.append(GameDTO(
                row['game_id'], row['title'], row['description'],
                row['release_date'], row['price'], row['genre'],
                row['publisher_name']
            ).to_dict())
        return games

    def get_game_by_id(self, game_id):
        conn = self._get_connection()
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT g.*, p.name as publisher_name 
            FROM Game g 
            LEFT JOIN Publisher p ON g.publisher_id = p.publisher_id 
            WHERE g.game_id = %s
        """
        cursor.execute(query, (game_id,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if result:
            return GameDTO(
                result['game_id'], result['title'], result['description'],
                result['release_date'], result['price'], result['genre'],
                result['publisher_name']
            ).to_dict()
        return None

    def add_game(self, game_data):
        conn = self._get_connection()
        cursor = conn.cursor()
        sql = """
            INSERT INTO Game (title, description, release_date, publisher_id, price, genre, status_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (
            game_data['title'], game_data['description'], game_data['release_date'],
            game_data['publisher_id'], game_data['price'], game_data['genre'],
            game_data.get('status_id', 2)
        ))
        conn.commit()
        game_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return game_id

    def get_users_by_game(self, game_id):
        """M:1 - отримати всіх користувачів, які мають цю гру"""
        conn = self._get_connection()
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT u.user_name, ug.purchase_date, ug.hours_played, ug.status
            FROM UserGame ug
            JOIN UserAccount u ON ug.user_id = u.user_id
            WHERE ug.game_id = %s
        """
        cursor.execute(query, (game_id,))
        result = cursor.fetchall()
        cursor.close()
        conn.close()
        return result

    def get_game_achievements(self, game_id):
        """Отримати всі досягнення для гри"""
        conn = self._get_connection()
        cursor = conn.cursor(dictionary=True)
        query = "SELECT * FROM Achievement WHERE game_id = %s"
        cursor.execute(query, (game_id,))
        result = cursor.fetchall()
        cursor.close()
        conn.close()
        return result