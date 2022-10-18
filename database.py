import sqlite3
import datetime
from sqlite3 import Error
import sys

def create_connection(path):
    connection = None
    try:
        connection = sqlite3.connect(path)
        print("Connection to SQLite DB successful")
    except Error as e:
        print(f"The error '{e}' occurred")
        sys.exit()
    return connection

class Database:

    #####################################################
    # Создание объекта
    #####################################################
    def __init__(self, db_file):
        """Инициализация объекта класса

        Args:
            db_file (sqlBD): Файл базы данных для бота
        """
        self.connection = sqlite3.connect(db_file)
        self.cursor = self.connection.cursor()


    #####################################################
    # Функции по работе с БД юзеров
    #####################################################
    def users_add(self, user_id):
        """Добавление пользователя

        Args:
            user_id (int): индивидуальный ключ бота

        Returns:
            bool: ?
        """
        with self.connection:
           return self.cursor.execute("INSERT INTO users (user_id) VALUES (?)", (user_id,))    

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
            column (string): колонка, которую нужно получить

        Returns:
            strint: информация из таблицы users по указанной колонке
        """
        with self.connection:
            result = self.cursor.execute(f"SELECT {column} FROM users WHERE user_id = ?", (user_id, )).fetchall()
            values = []
            for i in range(len(result)):
                values.append(result[i][0])
            return values

    def users_get_all(self):
        """функция парсинга 

        Returns:
            dict: 
                'user_id': айди тг; 
                'nickname': ник тг; 
                'key': привязанный ключ;
                'status': статус состояния в боте; 
                'access': админ или нет; 
        """
        data_dict = []
        with self.connection:
            for i in self.cursor.execute(f"SELECT user_id FROM users").fetchall():
                i = i[0]
                data_dict.append({"user_id": self.cursor.execute(f"SELECT user_id FROM users WHERE user_id = ?", (i,)).fetchone(),"nickname": self.cursor.execute(f"SELECT nickname FROM users WHERE user_id = ?", (i,)).fetchone(),\
                                "key": self.cursor.execute(f"SELECT key FROM users WHERE user_id = ?", (i,)).fetchone(), "status": self.cursor.execute(f"SELECT status FROM users WHERE user_id = ?", (i,)).fetchone(),\
                                "access": self.cursor.execute(f"SELECT access FROM users WHERE user_id = ?", (i,)).fetchone(), "first_sign": self.cursor.execute(f"SELECT first_sign FROM users WHERE user_id = ?", (i,)).fetchone(),\
                                "status_sign": self.cursor.execute(f"SELECT status_sign FROM users WHERE user_id = ?", (i,)).fetchone()})
        return data_dict

    def users_del(self, user_id):
            """Удаление пользователя

            Args:
                user_id (int): индивидуальный ключ бота

            Returns:
                bool: ?
            """
            with self.connection:
                return self.cursor.execute("DELETE from users where user_id = ?", (user_id,))

    #####################################################
    # Функции по работе с БД ключей
    #####################################################
    def keys_add(self, key):
        with self.connection:
           return self.cursor.execute("INSERT INTO keys (key) VALUES (?)", (key,))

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
        """функция парсингда любого столбца из БД ключей

        Args:
            key (int): ключ пользователя
            column (string): колонка(ки) с которой(ых) нужна инфа

        Returns:
            list: список значений столбцов
        """
        with self.connection:
            result = self.cursor.execute(f"SELECT {column} FROM keys WHERE key = ?", (key,)).fetchall()
            values = []
            if len(result) == 0:
                return ['удалён']
            for i in range(len(result)):
                values.append(result[i][0])
            return values

    def keys_get_all(self):
        """функция парсинга всех пользователей

        Returns:
            dict: 
                'key': ключ; 
                'name': имя; 
                'room': комната;
                'status': статус использования (вошли или нет); 
                'expires': истекает (дата в формате int); 
                'expiration_status': статус ключа (истёк или нет); 
                'user_id': id пользователя, которому привязан ключ; 
                'nickname': имя пользователя в ТГ, к которому привязан ключ
        """
        data_dict = []
        with self.connection:
            for i in self.cursor.execute(f"SELECT key FROM keys").fetchall():
                i = i[0]
                data_dict.append({"key": self.cursor.execute(f"SELECT key FROM keys WHERE key = ?", (i,)).fetchone(), "name": self.cursor.execute(f"SELECT name FROM keys WHERE key = ?", (i,)).fetchone(),\
                                "room": self.cursor.execute(f"SELECT room FROM keys WHERE key = ?", (i,)).fetchone(), "status": self.cursor.execute(f"SELECT status FROM keys WHERE key = ?", (i,)).fetchone(),\
                                "expires": self.cursor.execute(f"SELECT expires FROM keys WHERE key = ?", (i,)).fetchone(), "expiration_status": self.cursor.execute(f"SELECT expiration_status FROM keys WHERE key = ?", (i,)).fetchone(),\
                                "user_id": self.cursor.execute(f"SELECT user_id FROM keys WHERE key = ?", (i,)).fetchone(), "nickname": self.cursor.execute(f"SELECT nickname FROM keys WHERE key = ?", (i,)).fetchone()})
        return data_dict

    def keys_del(self, key):
            """Удаление ключа

            Args:
                user_id (int): индивидуальный ключ бота

            Returns:
                bool: ?
            """
            with self.connection:
                return self.cursor.execute("DELETE from keys where key = ?", (key,))

    #####################################################
    # Функции по работе с БД времени записи
    #####################################################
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

    def get_sign_user_id(self, column, user_id):
        """Функция парсинга любых данных с БД

        Args:
            column (string): значение столбца
            user_id (string): 

        Returns:
            datetime[]: массив запрошенных данных
        """
        with self.connection:
            result = self.cursor.execute(f"SELECT {column} FROM times WHERE id_user = ?", (user_id,)).fetchall()
            values = []
            for i in range(len(result)):
                values.append(result[i][0])
            return values

    def set_anything(self, time, column, var):
        """Функция редактирования состояния времени

        Args:
            time (datatime): время начала записи
            column (bool): значение столбца True - занят False - свободен

        Returns:
            None: None
        """
        with self.connection:
                return self.cursor.execute(f"UPDATE times SET {column} = ? WHERE datetime_start = ?", (var, time, ))

    def times_get_all(self, column, today):
        with self.connection:
            return self.cursor.execute(f"SELECT {column} FROM times WHERE datetime_start > ?", (today,)).fetchall()
