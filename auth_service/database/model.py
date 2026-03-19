from peewee import Model, AutoField, CharField, IntegerField
from .database import db


class Utilizator(Model):
    id = AutoField(primary_key=True)
    email = CharField(unique=True, max_length=100)
    password = CharField(max_length=255)
    role = IntegerField(index=True)

    class Meta:
        database = db
        table_name = "utilizatori"

