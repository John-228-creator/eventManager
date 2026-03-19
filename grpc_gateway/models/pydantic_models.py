from pydantic import BaseModel, EmailStr
from typing import Optional


class RegisterClientPayload(BaseModel):
    email: EmailStr
    password: str
    nume: Optional[str] = None
    prenume: Optional[str] = None
    social_media: Optional[dict] = None


class RegisterOwnerPayload(BaseModel):
    email: EmailStr
    password: str


class LoginPayload(BaseModel):
    email: EmailStr
    password: str


class TokenPayload(BaseModel):
    token: str


class PatchPasswordPayload(BaseModel):
    email: EmailStr
    new_password: str
