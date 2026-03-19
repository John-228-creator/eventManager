from typing import Optional, List
from dataclasses import dataclass, field


@dataclass
class ClientDB:
    email: str
    nume: Optional[str] = None
    prenume: Optional[str] = None
    social_media: Optional[dict] = field(default_factory=dict)
    lista_bilete: List[str] = field(default_factory=list)

    def to_dict(self):
        return {
            "email": self.email,
            "nume": self.nume,
            "prenume": self.prenume,
            "social_media": self.social_media,
            "lista_bilete": self.lista_bilete,
        }