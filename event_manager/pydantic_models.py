from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Optional, List

class ORMBase(BaseModel):
    model_config = {
        "populate_by_name": True,
        "from_attributes": True
    }


class EventQuery(BaseModel):
    id: Optional[int] = Field(None, ge=1)
    nume: Optional[str] = Field(None, min_length=2)
    owner: Optional[int] = Field(None, ge=1)
    locatie: Optional[str] = None
    available_tickets: Optional[int] = None


class EventCreate(BaseModel):
    # id_owner taken out, will be inserted in app login (from jwt token)
    nume: str = Field(min_length=2, alias="Nume")
    locatie: Optional[str] = Field(None, alias="Locatie")
    descriere: Optional[str] = Field(None, alias="Descriere")
    numarLocuri: int = Field(ge=1, alias="NumarLocuri")

    model_config = {"populate_by_name": True}

    @field_validator("nume")
    def validate_name(cls, v):
        if not v.strip():
            raise ValueError("Name cannot be empty")
        return v


class EventUpdate(BaseModel):
    nume: Optional[str] = Field(None, min_length=1, alias="Nume")
    locatie: Optional[str] = Field(None, alias="Locatie")
    descriere: Optional[str] = Field(None, alias="Descriere")
    numarLocuri: Optional[int] = Field(None, ge=1, alias="NumarLocuri")

    model_config = {"populate_by_name": True}

    @field_validator("nume")
    def validate_name(cls, v):
        if not v.strip():
            raise ValueError("Name cannot be empty")
        return v


class EventOut(ORMBase):
    id: int = Field(alias="ID")
    id_owner: int = Field(alias="ID_OWNER")
    nume: str = Field(alias="Nume")
    locatie: Optional[str] = Field(None, alias="Locatie")
    descriere: Optional[str] = Field(None, alias="Descriere")
    numarLocuri: Optional[int] = Field(None, alias="NumarLocuri")


# -------------------------
# ------- Pachete ---------
# -------------------------


class PachetQuery(BaseModel):
    id: Optional[int] = Field(None, ge=1)
    owner: Optional[int] = Field(None, ge=1)
    nume: Optional[str] = Field(None, min_length=1)
    locatie: Optional[str] = Field(None, min_length=1)
    numarLocuri: Optional[int] = Field(None, alias="NumarLocuri")
    descriere: Optional[str] = Field(None, alias="type")


class PachetCreate(ORMBase):
    # id_owner taken out, will be inserted in app logic (from jwt token)
    nume: str = Field(min_length=2, alias="Nume")
    locatie: Optional[str] = Field(None, alias="Locatie")
    descriere: Optional[str] = Field(None, alias="Descriere")
    numarLocuri: int = Field(gt=0, alias="NumarLocuri")
    event_ids: List[int] = Field(..., min_length=1)

    model_config = {"populate_by_name": True}

    @field_validator("event_ids")
    def validate_event_ids(cls, v):
        if len(set(v)) != len(v):
            raise ValueError("Duplicate event IDs are not allowed")
        return v


class PachetUpdate(ORMBase):
    nume: Optional[str] = Field(None, min_length=2, alias="Nume")
    locatie: Optional[str] = Field(None, alias="Locatie")
    descriere: Optional[str] = Field(None, alias="Descriere")
    numarLocuri: Optional[int] = Field(None, gt=0, alias="NumarLocuri")
    event_ids: Optional[List[int]] = Field(None, min_length=1)

    model_config = {
        "populate_by_name": True,
        "extra": "forbid",          # 🚫 unknown fields rejected
    }

    @field_validator("event_ids")
    @classmethod
    def validate_event_ids(cls, v):
        if v is None:
            return v
        if len(set(v)) != len(v):
            raise ValueError("Duplicate event IDs are not allowed")
        return v

    @model_validator(mode="after")
    def at_least_one_field_provided(self):
        if not any(
            value is not None
            for value in (
                self.nume,
                self.locatie,
                self.descriere,
                self.numarLocuri,
                self.event_ids,
            )
        ):
            raise ValueError("At least one field must be provided for update")
        return self




class PachetOut(ORMBase):
    id: int = Field(alias="ID")
    id_owner: int = Field(alias="ID_OWNER")
    nume: str = Field(alias="Nume")
    locatie: Optional[str] = Field(None, alias="Locatie")
    descriere: Optional[str] = Field(None, alias="Descriere")
    numarLocuri: int = Field(alias="NumarLocuri")


# -------------------------
# -------- Bilete ---------
# -------------------------


class BiletCreate(BaseModel):
    pachet_id: Optional[int] = Field(None, ge=1, alias="Pachet_ID")
    event_id: Optional[int] = Field(None, ge=1, alias="Eveniment_ID")
    client_id: str = Field(..., min_length=1, alias="Client_ID")

    model_config = {
        "populate_by_name": True
    }


class BiletQuery(BaseModel):
    cod: Optional[str] = Field(None, alias="COD")
    pachet_id: Optional[int] = Field(None, ge=1, alias="Pachet_ID")
    event_id: Optional[int] = Field(None, ge=1, alias="Eveniment_ID")
    client_id: Optional[str] = Field(None, alias="Client_ID")


class BiletOut(BaseModel):
    cod: str = Field(alias="COD")
    pachet_id: Optional[int] = Field(None, ge=1, alias="Pachet_ID")
    event_id: Optional[int] = Field(None, ge=1, alias="Eveniment_ID")
    client_id: str = Field(..., alias="Client_ID")

    model_config = {
        "from_attributes": True,
        "populate_by_name": True
    }


