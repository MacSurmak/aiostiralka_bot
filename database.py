from cgitb import reset
import re
import sqlite3
import datetime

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

    def keys_get_all(self, column):
        with self.connection:
            return self.cursor.execute(f"SELECT {column} FROM keys").fetchall()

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

    def add_times_start(self, time_start):
        with self.connection:
           return self.cursor.execute("INSERT INTO times (datetime_start) VALUES (?)", (time_start,))

    def times_set(self, time, column, value):
            """Запись какого-либо параметра ключа в БД

            Args:
                key (string): ключ
                column (string): название колонки, которую редактируем
                value (string): присваемое значение

            Returns:
                bool: ?
            """
            with self.connection:
                return self.cursor.execute(f"UPDATE times SET {column} = ? WHERE datetime_start = ?", (value, time,))

    def get_times(self, time, column):
        """Функция парсинга даты с БД

        Args:
            time (datetime): время начала записи
            column (string): значение столбца

        Returns:
            datetime[]: массив запрошенных datetime
        """
        with self.connection:
            result = self.cursor.execute(f"SELECT {column} FROM times WHERE datetime_start = ?", (time,)).fetchall()
            values = []
            for i in range(len(result)):
                values.append(datetime.datetime.strptime(result[i][0], '%Y-%m-%d %H:%M:%S'))
            return values

    def get_anything(self, time, column):
        """Функция парсинга любых данных с БД

        Args:
            time (datetime): время начала записи
            column (string): значение столбца

        Returns:
            datetime[]: массив запрошенных данных
        """
        with self.connection:
            result = self.cursor.execute(f"SELECT {column} FROM times WHERE datetime_start = ?", (time,)).fetchall()
            values = []
            for i in range(len(result)):
                values.append(result[i][0])
            return values

    def times_get_all(self, column, today):
        with self.connection:
            return self.cursor.execute(f"SELECT {column} FROM times WHERE datetime_start > ?", (today,)).fetchall()
