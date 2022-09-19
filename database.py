from cgitb import reset
import re
import sqlite3

class Database:

    def __init__(self, db_file):
        """Что это?

        Args:
            db_file (_type_): _description_
        """
        self.connection = sqlite3.connect(db_file)
        self.cursor = self.connection.cursor()


    def user_exists(self, user_id):
        """Выход

        Args:
            user_id (int): индивидуальный ключ бота

        Returns:
            bool: Вышел или нет
        """
        with self.connection:
            result = self.cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchall()
            return bool(len(result))

    def add_user(self, user_id):
        """Добавление пользователя

        Args:
            user_id (int): индивидуальный ключ бота

        Returns:
            bool: ?
        """
        with self.connection:
           return self.cursor.execute("INSERT INTO users (user_id) VALUES (?)", (user_id,))

    def get_nickname(self, user_id):
        """Получение никнейма пользователя

        Args:
            user_id (int): индивидуальный ключ бота

        Returns:
            string: никнейм пользователя
        """
        with self.connection:
            result = self.cursor.execute("SELECT nickname FROM users WHERE user_id = ?", (user_id,)).fetchall()
            for row in result:
                nickname = str(row[0])
            return nickname

    def set_nickname(self, user_id, nickname):
        """Запись никнейма пользователя в БД

        Args:
            user_id (int): индивидуальный ключ бота
            nickname (string): никнейм пользователя, который записывает данные

        Returns:
            bool: ?
        """
        with self.connection:
            return self.cursor.execute("UPDATE users SET nickname = ? WHERE user_id = ?", (nickname, user_id,))

    def get_key(self, user_id):
        with self.connection:
            result = self.cursor.execute("SELECT key FROM users WHERE user_id = ?", (user_id,)).fetchall()
            for row in result:
                key = str(row[0])
            return key

    def set_key(self, user_id, key):
        with self.connection:
            return self.cursor.execute("UPDATE users SET key = ? WHERE user_id = ?", (key, user_id,))

    def get_status(self, user_id):
        with self.connection:
            result = self.cursor.execute("SELECT status FROM users WHERE user_id = ?", (user_id,)).fetchall()
            for row in result:
                status = str(row[0])
            return status

    def set_status(self, user_id, status):
        with self.connection:
            return self.cursor.execute("UPDATE users SET status = ? WHERE user_id = ?", (status, user_id,))

    def get_access(self, user_id):
        with self.connection:
            result = self.cursor.execute("SELECT access FROM users WHERE user_id = ?", (user_id,)).fetchall()
            for row in result:
                status = str(row[0])
            return status

    def set_access(self, user_id, access):
        with self.connection:
            return self.cursor.execute("UPDATE users SET access = ? WHERE user_id = ?", (access, user_id,))

    def get_user_key(self, user_id):
        with self.connection:
            result = self.cursor.execute("SELECT key FROM users WHERE user_id = ?", (user_id,)).fetchall()
            for row in result:
                key = str(row[0])
            return key

    

    def key_exists(self, key):
        with self.connection:
            result = self.cursor.execute("SELECT * FROM keys WHERE key = ?", (key,)).fetchall()
            return bool(len(result))

    def key_not_used(self, key):
        with self.connection:
            result = self.cursor.execute("SELECT status FROM keys WHERE key = ?", (key,)).fetchall()
            return bool(result[0][0] == 'not_signed')

    def add_key(self, key):
        with self.connection:
           return self.cursor.execute("INSERT INTO keys (key) VALUES (?)", (key,))

    def set_creator(self, key, creator):
        with self.connection:
            return self.cursor.execute("UPDATE keys SET generated_by = ? WHERE key = ?", (creator, key,))

    def set_room(self, key, room):
        with self.connection:
            return self.cursor.execute("UPDATE keys SET room = ? WHERE key = ?", (room, key,))

    def get_room(self, key):
        """Функция получения комнаты пользователя

        Args:
            key (int): индвидуальный ключ пользователя

        Returns:
            string: номер комнаты
        """
        with self.connection:
            result = self.cursor.execute("SELECT room FROM keys WHERE key = ?", (key,)).fetchall()
            for row in result:
                room = str(row[0])
            return room

    def set_name(self, key, name):
        with self.connection:
            return self.cursor.execute("UPDATE keys SET name = ? WHERE key = ?", (name, key,))

    def get_name(self, key):
        with self.connection:
            result = self.cursor.execute("SELECT name FROM keys WHERE key = ?", (key,)).fetchall()
            for row in result:
                name = str(row[0])
            return name
    
    def get_key_status(self, key):
        with self.connection:
            result = self.cursor.execute("SELECT status FROM keys WHERE key = ?", (key,)).fetchall()
            for row in result:
                status = str(row[0])
            return status

    def set_key_status(self, key, status):
        with self.connection:
            return self.cursor.execute("UPDATE keys SET status = ? WHERE key = ?", (status, key,))

    def set_key_expiration_status(self, key, status):
        with self.connection:
            return self.cursor.execute("UPDATE keys SET expiration_status = ? WHERE key = ?", (status, key,))

    def get_key_expiration_status(self, key):
        with self.connection:
            result = self.cursor.execute("SELECT expiration_status FROM keys WHERE key = ?", (key,)).fetchall()
            status = ""
            for row in result:
                status = str(row[0])
            return status

    def get_key_expires(self, key):
        with self.connection:
            result = self.cursor.execute("SELECT expires FROM keys WHERE key = ?", (key,)).fetchall()
            for row in result:
                expires = str(row[0])
            return expires

    def set_key_expires(self, key, expires):
        with self.connection:
            return self.cursor.execute("UPDATE keys SET expires = ? WHERE key = ?", (expires, key,))

    def get_key_list(self):
        with self.connection:
            result = self.cursor.execute("SELECT key, name, room, status, expires, expiration_status FROM keys").fetchall()
            return result

