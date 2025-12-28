import inspect
from varname import varname

class BaseField:
    def __init__(self, name, db_type, py_type):
        self.name = name
        self.db_type = db_type
        self.py_type = py_type

    def sql_field_string(self):
        return f"{self.name} {self.db_type}"

    def type_verify(self, value):
        if isinstance(value, self.py_type):
            return True
        else:
            return False

    @staticmethod
    def transform_value(value):
        return value


class BaseNotPrimaryField(BaseField):
    def __init__(self, name, db_type, nullable, default, py_type, unique:bool=False):
        super().__init__(name, db_type, py_type)
        self.nullable = nullable
        self.default = default
        self.unique = unique



    def sql_field_string(self):
        sql_string = super().sql_field_string()
        if self.nullable:
            sql_string += " NOT NULL"
        if self.unique:
            sql_string += " UNIQUE"
        if self.default is not None:
            if isinstance(self.default, str):
                sql_string += f" DEFAULT '{self.default}'"
            else:
                sql_string += f" DEFAULT {self.default}"
        return f"{sql_string}"



class PrimaryField(BaseField):
    def __init__(self):
        super().__init__(varname(), 'INTEGER', int)

    def sql_field_string(self):
        sql_string = super().sql_field_string()
        return f"{sql_string} PRIMARY KEY AUTOINCREMENT"


class IntegerField(BaseNotPrimaryField):
    def __init__(self, nullable:bool=False, default:int=None, unique:bool=False, min_value:int=None, max_value:int=None):
        super().__init__(varname(), 'INTEGER', nullable, default, int, unique)
        self.min = min_value
        self.max = max_value

    def sql_field_string(self):
        super_string = super().sql_field_string()
        if self.min and self.max:
            super_string += f" CHECK ({self.min} <= {self.name} <= {self.max})"
        elif self.min is not None:
            super_string += f" CHECK ({self.name} >= {self.min})"
        elif self.max is not None:
            super_string += f" CHECK ({self.name} <= {self.max})"
        return super_string

    def type_verify(self, value):
        super_verify = super().type_verify(value)
        min_verify = True
        max_verify = True
        if self.min is not None:
            min_verify = value >= self.min
        if self.max is not None:
            max_verify = value <= self.max
        return super_verify and min_verify and max_verify

class CharField(BaseNotPrimaryField):
    def __init__(self, nullable:bool=False, default:str=None, unique:bool=False, max_length:int=None):
        super().__init__(varname(), 'TEXT', nullable, default, str, unique)
        self.max_length = max_length

    def sql_field_string(self):
        super_string = super().sql_field_string()
        if self.max_length is not None:
            super_string += f" CHECK (length({self.name}) >= {self.max_length})"
        return super_string

    def type_verify(self, value):
        super_verify = super().type_verify(value)
        max_length_verify = True
        if self.max_length is not None:
            max_length_verify = len(value) <= self.max_length
        return super_verify and max_length_verify

class BooleanField(BaseNotPrimaryField):
    def __init__(self, nullable:bool=False, default:int=0, unique:bool=False):
        super().__init__(varname(), 'INTEGER', nullable, default, bool, unique)

    @staticmethod
    def transform_value(value):
        return bool(value)

class ForeignKeyField(BaseNotPrimaryField):
    def __init__(self, table_ref, on_delete, related_name=None, nullable:bool=False, default:int=None, unique:bool=False):
        super().__init__(varname(), 'INTEGER', nullable, default, int, unique)
        self.table_ref_name = table_ref.__name__
        self.table_ref = table_ref
        self.on_delete = on_delete
        self.related_name = related_name

    def foreign_key_string(self):
        return f"FOREIGN KEY ({self.name}) REFERENCES {self.table_ref_name}(pk) ON DELETE {self.on_delete}"

    def transform_value(self, value):
        return self.table_ref.objects.get(pk=value)


