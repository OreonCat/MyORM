

from base_types.object_operator import Objects
from base_types import fields


def objected(cls):
    cls.objects = Objects(cls)
    for value in cls.get_related():
        value.source_table = cls
        rel_class = value.table_ref
        rel_class.objects.related.append(value)
    return cls