from peewee import Model, IntegerField, CharField, ForeignKeyField, AutoField, CompositeKey
from database.connection import db

class BaseModel(Model):
    class Meta:
        database = db


class Evenimente(BaseModel):
    ID = AutoField()
    ID_OWNER = IntegerField(null=False)
    Nume = CharField(unique=True)
    Locatie = CharField(null=True)
    Descriere = CharField(null=True)
    NumarLocuri = IntegerField(null=True)

    class Meta:
        db_table = "Evenimente"


class Pachete(BaseModel):
    ID = AutoField()
    ID_OWNER = IntegerField(null=False)
    Nume = CharField(unique=True)
    Locatie = CharField(null=True)
    Descriere = CharField(null=True)
    NumarLocuri = IntegerField(null=False)

    class Meta:
        db_table = "Pachete"


class Bilete(BaseModel):
    COD = CharField(primary_key=True, column_name="COD")
    Pachet_ID = ForeignKeyField(Pachete, column_name="PachetID", null=True, on_delete="CASCADE")
    Eveniment_ID = ForeignKeyField(Evenimente, column_name="EvenimentID", null=True, on_delete="CASCADE")
    Client_ID = CharField(column_name="ClientID")

    class Meta:
        db_table = "Bilete"


class Join_PE(BaseModel):
    Pachet_ID = ForeignKeyField(Pachete, column_name="PachetID", on_delete="CASCADE")
    Eveniment_ID = ForeignKeyField(Evenimente, column_name="EvenimentID", on_delete="CASCADE")

    class Meta:
        db_table = "Join_PE"
        primary_key = CompositeKey("Pachet_ID", "Eveniment_ID")
