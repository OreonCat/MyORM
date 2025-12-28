from base_types import fields, decorators
from base_types.base_models import BaseModel


@decorators.objected
class OtherTable (BaseModel):
    name = fields.CharField()
    height = fields.IntegerField()


@decorators.objected
class PostTable (BaseModel):
    title = fields.CharField()
    description = fields.CharField()
    likes = fields.IntegerField()
    is_posted = fields.BooleanField()


@decorators.objected
class NewTable (BaseModel):
    name = fields.CharField()
    number = fields.IntegerField()
    boolean = fields.BooleanField()

@decorators.objected
class Comment (BaseModel):
    user = fields.CharField()
    text = fields.CharField()
    post = fields.ForeignKeyField(PostTable, on_delete='CASCADE', related_name='comments')


comment = NewTable.objects.get(1)
comment.save()




