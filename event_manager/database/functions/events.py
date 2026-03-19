from typing import Tuple, Dict
from fastapi import HTTPException, status
from peewee import IntegrityError
from pydantic_models import *
from database.structure import *

# ------- Helper --------

def _event_is_locked(event_id: int) -> Tuple[bool, str]:
    """
    Checks whether an event is locked for update or deletion.

    Returns:
        (bool, str):
            bool -> True if locked, False otherwise
            str -> Reason why the event is locked
    """
    # Check if a ticket exists for this event
    if Bilete.select().where(Bilete.Eveniment_ID == event_id).exists():
        return True, "Event cannot be modified or deleted because tickets were already bought for it."

    # Check if the event is part of any package
    if Join_PE.select().where(Join_PE.Eveniment_ID == event_id).exists():
        return True, "Event cannot be modified or deleted because it is part of a package."

    return False, ""


# -----------------------
# Events (Evenimente) GET
# -----------------------

def list_events_filtered(params: EventQuery) -> list[EventOut]:
    query = Evenimente.select()

    if params.id is not None:
        query = query.where(Evenimente.ID == params.id)

    if params.owner is not None:
        query = query.where(Evenimente.ID_OWNER == params.owner)

    if params.nume is not None:
        query = query.where(Evenimente.Nume.contains(params.nume))

    if params.locatie is not None:
        query = query.where(Evenimente.Locatie.contains(params.locatie))

    if params.available_tickets is not None:
        query = query.where(Evenimente.NumarLocuri >= params.available_tickets)

    return [EventOut.model_validate(ev) for ev in query]



# ------------------------
# Events (Evenimente) POST
# ------------------------

def create_event(payload: EventCreate, id_owner: int) -> EventOut:
    try:
        ev = Evenimente.create(
            ID_OWNER=id_owner,
            Nume=payload.nume,
            Locatie=payload.locatie,
            Descriere=payload.descriere,
            NumarLocuri=payload.numarLocuri,
        )
        return EventOut.model_validate(ev)

    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Event with name '{payload.nume}' already exists."
        )


# -----------------------
# Events (Evenimente) PUT
# -----------------------

def update_event(event: Evenimente, payload: EventUpdate) -> None:
    locked, msg = _event_is_locked(event.ID)
    if locked:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=msg)

    update_fields = payload.model_dump(by_alias=True, exclude_none=True)

    if update_fields:
        Evenimente.update(**update_fields).where(Evenimente.ID == event.ID).execute()



# --------------------------
# Events (Evenimente) DELETE
# --------------------------

def delete_event(event_id: int) -> Optional[EventOut]:
    ev = Evenimente.get_or_none(Evenimente.ID == event_id)
    if not ev:
        return None

    is_locked, message = _event_is_locked(event_id)
    if is_locked:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=message
        )

    rep = EventOut.model_validate(ev)
    ev.delete_instance()
    return rep


def delete_events() -> Dict[str, List]:
    """
    Deletes all events that are not locked.
    Returns a dictionary with:
      - "deleted": list of EventOut for deleted events
      - "skipped": list of dicts {id: event_id, reason: str} for events that couldn't be deleted
    """
    events = list(Evenimente.select())
    deleted_events = []
    skipped_events = []

    for ev in events:
        try:
            deleted = delete_event(ev.ID)
            if deleted:
                deleted_events.append(deleted)
        except HTTPException as e:
            skipped_events.append({"id": ev.ID, "reason": str(e.detail)})

    return {"deleted": deleted_events, "skipped": skipped_events}
