from typing import Optional

from HATEOAS.commons import *
from pydantic_models import BiletOut


# ----------------------------------------
# --------- Bilete wrapper class ---------
# ----------------------------------------


class BileteCollection(HateoasCollection):
    data: List[BiletOut]


# ----------------------------------------
# ------- Bilete wrapper functions -------
# ----------------------------------------

base = "/tickets"

def bilet_links(bilet_id: str, eveniment_id: int) -> List[Link]:
    return [
        Link(rel="self",     href=f"{base}?id={bilet_id}", method="GET"),
        Link(rel="update",   href=f"{base}?id={bilet_id}", method="PUT"),
        Link(rel="delete",   href=f"{base}?id={bilet_id}", method="DELETE"),
        Link(rel="list",     href=base, method="GET"),
        Link(rel="create",   href=base, method="POST"),
        Link(rel="event", href=f"/events?id={eveniment_id}", method="GET")
    ]


def bilet_created_links(bilet_id: str, ev_id: Optional[int], packet_id: Optional[int]) -> List[Link]:
    ID = ev_id if ev_id is not None else packet_id
    rel_base = "events" if ev_id is not None else "event-packets"
    return [
        Link(rel="self",   href=f"{base}?id={bilet_id}", method="GET"),
        Link(rel="update", href=f"{base}?id={bilet_id}", method="PUT"),
        Link(rel="delete", href=f"{base}?id={bilet_id}", method="DELETE"),
        Link(rel="list",   href=base, method="GET"),
        Link(rel=rel_base, href=f"/{rel_base}?id={ID}", method="GET")
    ]


def bilet_deleted_links() -> List[Link]:
    return [
        Link(rel="list",        href=base, method="GET"),
        Link(rel="create",      href=base, method="POST"),
        Link(rel="delete_all",  href=base, method="DELETE"),
    ]


def bilete_collection_links() -> List[Link]:
    return [
        Link(rel="self",        href=base, method="GET"),
        Link(rel="create",      href=base, method="POST"),
        Link(rel="delete_all",  href=base, method="DELETE"),
    ]
