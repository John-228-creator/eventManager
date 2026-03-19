from fastapi import APIRouter, Response, Path
from auth.dependencies import *
from database import functions as dbf
from database.structure import Evenimente
from pydantic_models import EventQuery, EventCreate, EventUpdate
from HATEOAS.evenimente import *

router = APIRouter(prefix="/events")


# -------------------------------------------------------------------
# ---------------------------- HELPER -------------------------------
# -------------------------------------------------------------------

def require_event_owner(event_id: int, user: dict) -> Evenimente:
    ev = Evenimente.get_or_none(Evenimente.ID == event_id)
    if not ev:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    if ev.ID_OWNER != user["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not the event owner",
        )

    return ev


# ---------------------------------------------------------------
# --------------------------- GET -------------------------------
# ---------------------------------------------------------------

@router.get("", response_model=EventCollection)
def route_events(params: EventQuery = Depends()):
    events = dbf.list_events_filtered(params)

    return EventCollection(data=events, links=events_collection_links())



# -----------------------------------------------------------------
# ----------------------------- POST ------------------------------
# -----------------------------------------------------------------


@router.post("", response_model=EventCollection, status_code=status.HTTP_201_CREATED)
def route_create_event(
    payload: EventCreate,
    user: dict = Depends(require_owner)
):
    event = dbf.create_event(payload=payload, id_owner=user["id"])
    return EventCollection(data=[event], links=event_links(event.id))


# ------------------------------------------------------------------
# ----------------------------- PATCH ------------------------------
# ------------------------------------------------------------------


@router.patch("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def route_update_event(
    payload: EventUpdate,
    id: int = Path(..., ge=1),
    user: dict = Depends(require_owner),
):
    event = require_event_owner(id, user)
    dbf.update_event(event=event, payload=payload)
    return None




# -----------------------------------------------------------------------
# ----------------------------- DELETE ALL ------------------------------
# -----------------------------------------------------------------------


@router.delete("", response_model=Optional[EventCollection])
def delete_all_events(
    response: Response,
    _: dict = Depends(require_admin) # Only admin can delete all events
):
    deleted_dict = dbf.delete_events()
    deleted_list = deleted_dict.get("deleted", [])

    if not deleted_list:
        response.status_code = status.HTTP_204_NO_CONTENT
        return None

    return EventCollection(
        data=deleted_list,
        links=events_collection_links(),
    )


# -----------------------------------------------------------------------
# ----------------------------- DELETE ONE ------------------------------
# -----------------------------------------------------------------------


@router.delete("/{id}", response_model=EventCollection)
def delete_event(
    id: int = Path(..., ge=1),
    user: dict = Depends(get_current_user),
):

    role = user["role"]

    if role not in {auth_pb2.ADMIN, auth_pb2.OWNER_EVENT}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can't delete this event")

    if role == auth_pb2.OWNER_EVENT:
        require_event_owner(id, user)

    deleted = dbf.delete_event(id)

    if deleted is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")

    return EventCollection(data=[deleted], links=event_deleted_links())


