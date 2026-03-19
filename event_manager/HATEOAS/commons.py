from pydantic import BaseModel
from typing import List, Any


class Link(BaseModel):
    rel: str
    href: str
    method: str


class HateoasCollection(BaseModel):
    data: List[Any]
    links: List[Link]