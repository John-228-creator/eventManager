from HATEOAS.commons import *
from pydantic_models import PachetOut


# -------------------------------------
# ------- Pachete wrapper class -------
# -------------------------------------


class PacheteCollection(HateoasCollection):
    data: List[PachetOut]


# -------------------------------------------
# ------ Pachete HATEOAS link builders ------
# -------------------------------------------

base = "/event-packets"

def pachet_links(pachet_id: int) -> List[Link]:
    return [
        Link(rel="self",     href=f"{base}?id={pachet_id}", method="GET"),
        Link(rel="update",   href=f"{base}/{pachet_id}", method="PATCH"),
        Link(rel="delete",   href=f"{base}/{pachet_id}", method="DELETE"),
        Link(rel="list",     href=base, method="GET"),
        Link(rel="create",   href=base, method="POST"),
    ]


def pachet_created_links(pachet_id: int) -> List[Link]:
    return [
        Link(rel="self",     href=f"{base}?id={pachet_id}", method="GET"),
        Link(rel="update",   href=f"{base}/{pachet_id}", method="PATCH"),
        Link(rel="delete",   href=f"{base}/{pachet_id}", method="DELETE"),
        Link(rel="list",     href=base, method="GET"),
    ]


def pachet_deleted_links() -> List[Link]:
    return [
        Link(rel="list",        href=base, method="GET"),
        Link(rel="create",      href=base, method="POST"),
        Link(rel="delete_all",  href=base, method="DELETE"),
    ]


def pachete_collection_links() -> List[Link]:
    return [
        Link(rel="self",        href=base, method="GET"),
        Link(rel="create",      href=base, method="POST"),
        Link(rel="delete_all",  href=base, method="DELETE"),
    ]
