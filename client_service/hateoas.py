from pydantic import BaseModel
from typing import List
from database.pydantic_model import ClientOut


class Link(BaseModel):
    rel: str
    href: str
    method: str


class ClientOutHATEOAS(ClientOut):
    links: List[Link]


class ClientMeOutHATEOAS(ClientOutHATEOAS):
    role: str


# ---------------- Client Links ----------------
def generate_client_links(email: str) -> List[Link]:
    base = "/clients"
    return [
        Link(rel="self_query", href=f"{base}?email={email}", method="GET"),
        Link(rel="update", href=f"{base}?email={email}", method="PATCH"),
        Link(rel="delete", href=f"{base}?email={email}", method="DELETE"),
        Link(rel="add_ticket", href=f"{base}/{email}/ticket", method="POST"),
        Link(rel="collection", href=f"{base}", method="GET"),
        Link(rel="create", href=f"{base}", method="POST"),
    ]


# ---------------- Admin Links ----------------
def generate_admin_links() -> List[Link]:
    """
    Generate HATEOAS links for admin user.
    Admins can list all clients and create new clients.
    """
    base = "/clients"
    return [
        Link(rel="all_clients", href=f"{base}", method="GET"),
        Link(rel="create_client", href=f"{base}", method="POST"),
    ]

# ---------------- Owner Event Links ----------------

def generate_owner_event_links(email: str) -> List[Link]:
    base = "/clients"
    return [
        Link(rel="self_query", href=f"{base}?email={email}", method="GET"),
    ]
