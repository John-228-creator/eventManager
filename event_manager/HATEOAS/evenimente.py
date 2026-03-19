from HATEOAS.commons import *
from pydantic_models import EventOut


# --------------------------------------
# -------- Events wrapper class --------
# --------------------------------------


class EventCollection(HateoasCollection):
    data: List[EventOut]


# --------------------------------------
# ------ Events wrapper functions ------
# --------------------------------------


base = "/events"


def event_links(event_id: int) -> List[Link]:
    return [
        Link(rel="self",      href=f"{base}?id={event_id}", method="GET"),
        Link(rel="update",    href=f"{base}/{event_id}",    method="PATCH"),
        Link(rel="delete",    href=f"{base}/{event_id}",    method="DELETE"),
        Link(rel="list",      href=f"{base}",               method="GET"),
        Link(rel="create",    href=f"{base}",               method="POST"),
    ]

def event_created_links(event_id: int) -> List[Link]:
    return [
        Link(rel="self",   href=f"{base}?id={event_id}", method="GET"),
        Link(rel="parent", href=f"{base}",               method="GET"),
        Link(rel="create", href=f"{base}",               method="POST"),
        Link(rel="update", href=f"{base}/{event_id}",    method="PATCH"),
        Link(rel="delete", href=f"{base}/{event_id}",    method="DELETE"),
        Link(rel="list",   href=base, method="GET"),
    ]

def event_updated_links(event_id: int) -> List[Link]:
    return [
        Link(rel="self",   href=f"{base}?id={event_id}", method="GET"),
        Link(rel="parent", href=f"{base}",               method="GET"),
        Link(rel="create", href=f"{base}",               method="POST"),
        Link(rel="update", href=f"{base}/{event_id}",    method="PATCH"),
        Link(rel="delete", href=f"{base}/{event_id}",    method="DELETE"),
        Link(rel="list",   href=base, method="GET"),
    ]

def event_deleted_links() -> List[Link]:
    return [
        Link(rel="list",       href=base, method="GET"),
        Link(rel="create",     href=base, method="POST"),
        Link(rel="delete_all", href=base, method="DELETE")
    ]

def events_collection_links() -> List[Link]:
    return [
        Link(rel="self",        href=base, method="GET"),
        Link(rel="create",      href=base, method="POST"),
        Link(rel="delete_all",  href=base, method="DELETE")
    ]
