import sqlite3

from settings import DATABASE_LINK

class DBConnection:
    link = DATABASE_LINK
    timeout = 3

    @classmethod
    def get(cls, command:str):
        try:
            conn = sqlite3.connect(cls.link, timeout=cls.timeout)
        except Exception as e:
            print(e)
        else:
            cursor = conn.cursor()
            cursor.execute(command)
            data = cursor.fetchall()
            conn.close()
            return data

    @classmethod
    def post(cls, command: str):
        if command is None:
            print("Изменения не внесены")
            return
        try:
            conn = sqlite3.connect(cls.link, timeout=cls.timeout)
        except Exception as e:
            print(e)
        else:
            conn.execute("PRAGMA foreign_keys = ON")
            cursor = conn.cursor()
            cursor.execute(command)
            conn.commit()
            conn.close()
            print("Data inserted")