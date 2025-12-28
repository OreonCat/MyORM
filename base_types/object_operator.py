import sqlite3
from dataclasses import fields

from settings import DATABASE_LINK
from base_types.db_connection import DBConnection

class QuerySet:
    def __init__(self, field_set, method, table_name, type_field_set, related):
        for key, value in field_set.items():
            setattr(self, key, value)
        self.__method = method
        self.__table_name = table_name
        self.__type_field_set = type_field_set
        self.__ignore_fields = []
        if method == "UPDATE":
            self._origin_field_set = field_set
        if 'pk' in self.__dict__:
            for r in related:
                setattr(self, r.related_name, RelatedObjects(r.source_table, self.pk, r.name))
                self.__ignore_fields.append(r.related_name)


    def transform_foreign_keys(self):
        for key, value in self.get_fields().items():
            if isinstance (value, QuerySet):
                self.__dict__[key] = value.pk


    def verify_fields(self):
        self.transform_foreign_keys()
        for key, value in self.get_fields().items():
            if not self.__type_field_set[key].type_verify(value):
                print(f"Ошибка верификации поля - {key}")
                return False
        return True


    def get_fields(self):
        field_collection = {}
        for key, value in self.__dict__.items():
            if not key.startswith('_') and key not in self.__ignore_fields:
                field_collection[key] = value
        return field_collection

    def sql_insert_string(self):
        keys = ""
        values = ""
        for key, value in self.get_fields().items():
            keys += f"{key},"
            if isinstance(value, str):
                values += f"'{value}',"
            else:
                values += f"{value},"

        keys = keys[:-1] + ""
        values = values[:-1] + ""
        sql_string = f"INSERT INTO {self.__table_name} ({keys}) VALUES ({values})"
        return sql_string

    def sql_delete_string(self):
        if not self.pk:
            raise Exception("pk must be set")
        sql_string = f"DELETE FROM {self.__table_name} WHERE pk = {self.pk}"
        return sql_string

    def sql_update_string(self):
        sql_field_update_string = ""
        for key, value in self.get_fields().items():
            if value != self._origin_field_set[key]:
                if isinstance(value, str):
                    sql_field_update_string += f"{key}='{value}',"
                else:
                    sql_field_update_string += f"{key}={value},"
        if len(sql_field_update_string) == 0:
            return None
        sql_field_update_string = sql_field_update_string[:-1]
        sql_string = f"UPDATE {self.__table_name} SET {sql_field_update_string} WHERE pk={self.pk}"
        return sql_string


    def save(self):
        if not self.verify_fields():
            print("Ошибка верификации")
            return
        if self.__method == "INSERT":
            DBConnection.post(self.sql_insert_string())
        elif self.__method == "UPDATE":
            DBConnection.post(self.sql_update_string())
        elif self.__method == "DELETE":
            DBConnection.post(self.sql_delete_string())

    def delete(self):
        self.__method = "DELETE"
        self.save()

    def __repr__(self):
        return f"QuerySet: {self.__table_name} {self.get_fields()}"



class Objects:
    def __init__(self, parent_class):
        self.field_set = parent_class.get_fields()
        self.parent_class = parent_class
        self.related = []

    def new(self, **kwargs):
        new_field_set:dict = self.field_set.copy()
        new_field_set.pop("pk")
        query_set_collection = {}
        for key, value in new_field_set.items():
            if kwargs.get(key) is not None:
                query_set_collection[key] = kwargs.get(key)
            else:
                query_set_collection[key] = None
        return QuerySet(query_set_collection, "INSERT", self.parent_class.__name__, self.field_set, [])

    def all(self):
        sql_string = f"SELECT * FROM {self.parent_class.__name__}"
        database_data = DBConnection.get(sql_string)
        return self._get_query_set_collection(database_data)

    def get(self, pk:int):
        sql_string = f"SELECT * FROM {self.parent_class.__name__} WHERE pk={pk}"
        database_data = DBConnection.get(sql_string)
        if len(database_data) == 0:
            return None
        query_set_data = self._database_to_fields(database_data[0])
        return QuerySet(query_set_data, "UPDATE", self.parent_class.__name__, self.field_set, self.related)

    def filter(self, **kwargs):
        sql_string = f"SELECT * FROM {self.parent_class.__name__} WHERE "
        filter_string = ""
        if not kwargs:
            return self.all()
        for key, value in kwargs.items():
            if isinstance(value, str):
                filter_string += f"{key}='{value}' AND "
            else:
                if key.endswith("__lt"):
                    filter_string += f"{key[:-4]}<{value} AND "
                elif key.endswith("__gt"):
                    filter_string += f"{key[:-4]}>{value} AND "
                elif key.endswith("__le"):
                    filter_string += f"{key[:-4]}<={value} AND "
                elif key.endswith("__ge"):
                    filter_string += f"{key[:-4]}>={value} AND "
                else:
                    filter_string += f"{key}={value} AND "
        filter_string = filter_string[:-5]
        sql_string += filter_string
        database_data = DBConnection.get(sql_string)
        return self._get_query_set_collection(database_data)


    def _database_to_fields(self, database_data):
        iterator = 0
        query_set_data = {}
        for key, value in self.field_set.items():
            query_set_data[key] = value.transform_value(database_data[iterator])
            iterator += 1
        return query_set_data

    def _get_query_set_collection(self, database_data):
        query_set_collection = []
        for data in database_data:
            query_set_data = self._database_to_fields(data)
            query_set_collection.append(QuerySet(query_set_data, "UPDATE", self.parent_class.__name__, self.field_set, self.related))
        return query_set_collection




class RelatedObjects(Objects):
    def __init__(self, parent_class, pk, name):
        super().__init__(parent_class)
        self.pk = pk
        self.name = name

    def all(self):
        sql_string = f"SELECT * FROM {self.parent_class.__name__} WHERE {self.name}={self.pk}"
        print(sql_string)
        database_data = DBConnection.get(sql_string)
        return self._get_query_set_collection(database_data)


