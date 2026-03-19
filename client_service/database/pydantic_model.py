from pydantic import BaseModel, EmailStr, model_validator
from typing import Optional, List, Dict
import json


# ----------------------------------------------

class ClientCreate(BaseModel):
    email: EmailStr
    nume: Optional[str] = None
    prenume: Optional[str] = None
    social_media: Optional[Dict[str, str]] = None



class ClientQuery(BaseModel):
    email: Optional[EmailStr] = None
    nume: Optional[str] = None
    prenume: Optional[str] = None
    social_media: Optional[Dict[str, str]] = None

    @model_validator(mode="before")
    def parse_social_media(cls, values):
        sm = values.get("social_media")
        if sm and isinstance(sm, str):
            try:
                values["social_media"] = json.loads(sm)
            except json.JSONDecodeError:
                raise ValueError("Invalid social_media JSON")
        return values



class ClientUpdate(BaseModel):
    nume: Optional[str] = None
    prenume: Optional[str] = None
    social_media: Optional[Dict[str, str]] = None

    model_config = {
        "extra": "forbid"
    }



class ClientOut(BaseModel):
    email: EmailStr
    nume: Optional[str] = None
    prenume: Optional[str] = None
    social_media: Optional[dict] = None
    lista_bilete: Optional[List[str]] = None


