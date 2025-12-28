

import sqlite3
from base_types import fields
from base_types.fields import BaseField, ForeignKeyField
from settings import DATABASE_LINK
from base_types.db_connection import DBConnection


class BaseModel:
    pk = fields.PrimaryField()

    @classmethod
    def get_fields(cls):
        collection = {'pk': cls.pk}
        for key, value in cls.__dict__.items():
            if isinstance(value, BaseField):
                collection[key] = value
        return collection

    @classmethod
    def create_fields_sql(cls):
        collection = cls.get_fields()
        sql_field_string = "("
        foreign_keys = []
        for key, value in collection.items():
            sql_field_string += value.sql_field_string() + ","
            if isinstance(value, ForeignKeyField):
                foreign_keys.append(value)
        for key in foreign_keys:
            sql_field_string += key.foreign_key_string() + ","
        sql_field_string = sql_field_string[:-1] + ")"
        return sql_field_string


    @classmethod
    def create_table(cls):
        #print(f"CREATE TABLE IF NOT EXISTS {cls.__name__} {cls.create_fields_sql()}")
        DBConnection.post(f"CREATE TABLE IF NOT EXISTS {cls.__name__} {cls.create_fields_sql()}")
        print("Table created successfully")

    @classmethod
    def drop_table(cls):
        DBConnection.post(f"DROP TABLE IF EXISTS {cls.__name__}")
        print("Table dropped")

    @classmethod
    def get_table_info(cls):
        info_fields = DBConnection.get(f"PRAGMA table_info({cls.__name__})")
        result = f"TABLE {cls.__name__} \nFIELDS\n"
        for field_info in info_fields:
            result += f"{field_info[1]}\n"
        return result

    @classmethod
    def get_related(cls):
        related = []
        for value in cls.get_fields().values():
            if isinstance(value, ForeignKeyField):
                related.append(value)

        return related



