import mysql.connector
from config import db_config

class UserDAO:
    def __init__(self):
        self.db_config = db_config

    def _get_connection(self):
        return mysql.connector.connect(**self.db_config)

    def get_all_users(self):
        conn = self._get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM UserAccount")
        result = cursor.fetchall()
        cursor.close()
        conn.close()
        return result

    def get_user_by_id(self, user_id):
        conn = self._get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM UserAccount WHERE user_id = %s", (user_id,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return result

    def add_user(self, user):
        conn = self._get_connection()
        cursor = conn.cursor()
        sql = """INSERT INTO UserAccount 
                (user_name, email, password_hash, signup_date, status, country) 
                VALUES (%s, %s, %s, CURDATE(), 'active', %s)"""
        cursor.execute(sql, (user['user_name'], user['email'], user['password_hash'], user['country']))
        conn.commit()
        user_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return user_id

    def update_user(self, user_id, data):
        conn = self._get_connection()
        cursor = conn.cursor()
        sql = "UPDATE UserAccount SET user_name=%s, email=%s, country=%s WHERE user_id=%s"
        cursor.execute(sql, (data['user_name'], data['email'], data['country'], user_id))
        conn.commit()
        affected = cursor.rowcount
        cursor.close()
        conn.close()
        return affected

    def delete_user(self, user_id):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM UserAccount WHERE user_id = %s", (user_id,))
        conn.commit()
        affected = cursor.rowcount
        cursor.close()
        conn.close()
        return affected