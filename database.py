from cgitb import reset
import re
import sqlite3

class Database:

    def __init__(self, db_file):
        """Инициализация объекта класса

        Args:
            db_file (sqlBD): Файл базы данных для бота
        """
        self.connection = sqlite3.connect(db_file)
        self.cursor = self.connection.cursor()

    def users_set(self, user_id, column, value):
            """Запись какого-либо параметра пользователя в БД

            Args:
                user_id (int): индивидуальный номер пользователя
                column (string): название колонки, которую редактируем
                value (string): присваемое значение

            Returns:
                bool: ?
            """
            with self.connection:
                return self.cursor.execute(f"UPDATE users SET {column} = ? WHERE user_id = ?", (value, user_id,))

    def users_get(self, user_id, column):
        """Получает из таблицы users значения указанной колонки

        Args:
            user_id (int): индивидуальный ключ пользователя
            column (string): нужная колонка, которую нужно получить

        Returns:
            strint: информация из таблицы users по указанной колонке
        """
        with self.connection:
            result = self.cursor.execute(f"SELECT {column} FROM users WHERE user_id = ?", (user_id,)).fetchall()
            values = []
            for i in range(len(result)):
                values.append(result[i][0])
            return values

    def keys_set(self, key, column, value):
            """Запись какого-либо параметра ключа в БД

            Args:
                key (string): ключ
                column (string): название колонки, которую редактируем
                value (string): присваемое значение

            Returns:
                bool: ?
            """
            with self.connection:
                return self.cursor.execute(f"UPDATE keys SET {column} = ? WHERE key = ?", (value, key,))

    def keys_get(self, key, column):
        with self.connection:
            result = self.cursor.execute(f"SELECT {column} FROM keys WHERE key = ?", (key,)).fetchall()
            values = []
            for i in range(len(result)):
                values.append(result[i][0])
            return values

    def add_user(self, user_id):
        """Добавление пользователя

        Args:
            user_id (int): индивидуальный ключ бота

        Returns:
            bool: ?
        """
        with self.connection:
           return self.cursor.execute("INSERT INTO users (user_id) VALUES (?)", (user_id,))    

    def add_key(self, key):
        with self.connection:
           return self.cursor.execute("INSERT INTO keys (key) VALUES (?)", (key,))

    # def get_room(self, key):
    #     """Функция получения комнаты пользователя

    #     Args:
    #         key (int): индвидуальный ключ пользователя

    #     Returns:
    #         string: номер комнаты
    #     """
    #     with self.connection:
    #         result = self.cursor.execute("SELECT room FROM keys WHERE key = ?", (key,)).fetchall()
    #         for row in result:
    #             room = str(row[0])
    #         return room

    # def set_name(self, key, name):
    #     with self.connection:
    #         return self.cursor.execute("UPDATE keys SET name = ? WHERE key = ?", (name, key,))

    # def get_name(self, key):
    #     with self.connection:
    #         result = self.cursor.execute("SELECT name FROM keys WHERE key = ?", (key,)).fetchall()
    #         for row in result:
    #             name = str(row[0])
    #         return name
    
    # def get_key_status(self, key):
    #     with self.connection:
    #         result = self.cursor.execute("SELECT status FROM keys WHERE key = ?", (key,)).fetchall()
    #         for row in result:
    #             status = str(row[0])
    #         return status

    # def set_key_status(self, key, status):
    #     with self.connection:
    #         return self.cursor.execute("UPDATE keys SET status = ? WHERE key = ?", (status, key,))

    # def set_key_expiration_status(self, key, status):
    #     with self.connection:
    #         return self.cursor.execute("UPDATE keys SET expiration_status = ? WHERE key = ?", (status, key,))

    # def get_key_expiration_status(self, key):
    #     with self.connection:
    #         result = self.cursor.execute("SELECT expiration_status FROM keys WHERE key = ?", (key,)).fetchall()
    #         status = ""
    #         for row in result:
    #             status = str(row[0])
    #         return status

    # def get_key_expires(self, key):
    #     with self.connection:
    #         result = self.cursor.execute("SELECT expires FROM keys WHERE key = ?", (key,)).fetchall()
    #         for row in result:
    #             expires = str(row[0])
    #         return expires

    # def set_key_expires(self, key, expires):
    #     with self.connection:
    #         return self.cursor.execute("UPDATE keys SET expires = ? WHERE key = ?", (expires, key,))

    # def get_key_list(self):
    #     with self.connection:
    #         result = self.cursor.execute("SELECT key, name, room, status, expires, expiration_status FROM keys").fetchall()
    #         return result

