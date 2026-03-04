import mysql.connector
import pandas as pd

class DatabaseConnection:
    def __init__(self, config):
        self.config = config
        self.connection = None
        self.cursor = None

    def connect(self):
        try:
            self.connection = mysql.connector.connect(**self.config)
            self.cursor = self.connection.cursor()

            if self.connection.is_connected():
                print("Подключение к базе успешно")

        except Exception as e:
            print("Ошибка подключения:", e)

    def test_connection(self):
        try:
            self.cursor.execute("SELECT 1")
            result = self.cursor.fetchone()
            print("Ответ сервера:", result)
        except Exception as e:
            print("Ошибка при тестовом запросе:", e)

    def close(self):
        if self.cursor:
            self.cursor.close()
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("Соединение закрыто")
db_config = {
    'user': 'j30084097_13418',
    'password': 'pPS090207/()',
    'host': 'srv221-h-st.jino.ru',
    'database': 'j30084097_13418',
    'port': 3306
}

db = DatabaseConnection(db_config)

db.connect()
db.test_connection()
db.close()

class SQLTable:
    def __init__(self, db_config, table_name):
        self.db_config = db_config
        self.table_name = table_name
        self.connection = mysql.connector.connect(**db_config)
        self.cursor = self.connection.cursor()
        self.columns = []

        if not self._check_table_exists():
            print(f"Error: Table '{self.table_name}' does not exist. Please use create_table method to create it.")
        else:
            self._update_column_names()

    def _check_table_exists(self):
        query = f"SHOW TABLES LIKE '{self.table_name}'"
        self.cursor.execute(query)
        return self.cursor.fetchone() is not None

    def _update_column_names(self):
        query = f"SHOW COLUMNS FROM {self.table_name}"
        self.cursor.execute(query)
        self.columns = [row[0] for row in self.cursor.fetchall()]

    def create_table(self, columns):
        column_definition = ', '.join(f"`{name}` {type}" for name, type in columns.items())
        query = f"""
        CREATE TABLE IF NOT EXISTS {self.table_name} (
            `id` INT AUTO_INCREMENT PRIMARY KEY,
            {column_definition}
        )
        """
        cursor = self.connection.cursor()
        try:
            cursor.execute(query)
            self.connection.commit()
        finally:
            cursor.close()
        self._update_column_names()
        print(f"Table '{self.table_name}' created with columns {self.columns}.")

    def insert_row(self, data):
        columns = ', '.join(f"`{k}`" for k in data.keys())
        placeholders = ', '.join(['%s'] * len(data))
        values = tuple(data.values())

        query = f"INSERT INTO {self.table_name} ({columns}) VALUES ({placeholders})"
        cursor = self.connection.cursor()
        try:
            cursor.execute(query, values)
            self.connection.commit()
        finally:
            cursor.close()

    def drop_table(self):
        cursor = self.connection.cursor()
        try:
            query = f"DROP TABLE IF EXISTS {self.table_name}"
            cursor.execute(query)
            self.connection.commit()
        finally:
            cursor.close()
        print(f"Table '{self.table_name}' has been dropped.")

    def _find_primary_key(self):
        cursor = self.connection.cursor()
        try:
            cursor.execute(f"SHOW KEYS FROM {self.table_name} WHERE Key_name = 'PRIMARY'")
            result = cursor.fetchone()
            if result:
                return result[4]
        finally:
            cursor.close()
        return None

    def select(self, columns="*", where=None, params=None):

        if isinstance(columns, list):
            columns = ", ".join(f"`{col}`" for col in columns)

        query = f"SELECT {columns} FROM {self.table_name}"

        if where:
            query += f" WHERE {where}"

        cursor = self.connection.cursor()
        try:
            cursor.execute(query, params or ())
            result = cursor.fetchall()
            return result
        finally:
            cursor.close()



db_config = {
    'user': 'j30084097_13418',
    'password': 'pPS090207/()',
    'host': 'srv221-h-st.jino.ru',
    'database': 'j30084097_13418',
    'port': 3306
}

# создаём объект таблицы
users = SQLTable(db_config, "users")

# если таблицы нет — создаём
users.create_table({
    "name": "VARCHAR(100)",
    "age": "INT"
})

# вставляем данные
users.insert_row({"name": "Artem", "age": 20})
users.insert_row({"name": "Ivan", "age": 25})

# выбираем всё
all_rows = users.select()
print("Все записи:", all_rows)

# выбираем с условием
filtered = users.select(where="age > %s", params=(21,))
print("Возраст больше 21:", filtered)

# удалить таблицу (если нужно)
# users.drop_table()

db_config = {
        'user': 'j30084097_13418',
        'password': 'pPS090207/()',
        'host': 'srv221-h-st.jino.ru',
        'database': 'j30084097_13418'
}

