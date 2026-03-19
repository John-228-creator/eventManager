from typing import List, Optional, Tuple, Set
from fastapi import HTTPException, status
from peewee import IntegrityError, fn

from pydantic_models import PachetCreate, PachetOut, PachetUpdate, PachetQuery
from database.structure import *

# ---------------------------------------------------------
# ---------------------- HELPERS --------------------------
# ---------------------------------------------------------

def _pachet_is_locked(pachet_id: int) -> Tuple[bool, str]:
    if Bilete.select().where(Bilete.Pachet_ID == pachet_id).exists():
        return True, "Pachet was already bought"
    return False, ""


def _load_pachet_events(pachet_id: int) -> dict[int, Evenimente]:
    joins = Join_PE.select().where(Join_PE.Pachet_ID == pachet_id)
    return {j.Eveniment_ID.ID: j.Eveniment_ID for j in joins}


def _load_events_for_update(event_ids: Set[int]) -> List[Evenimente]:
    events = list(Evenimente.select().where(Evenimente.ID.in_(event_ids)).for_update())

    if len(events) != len(event_ids):
        raise HTTPException(status_code=404, detail="One or more events not found")

    return events


def _apply_seat_changes(curr_ev: dict[int, Evenimente], curr_nr: int, new_ev: List[Evenimente], new_numar: int) -> Tuple[Set[int], Set[int]]:

    current_ids = set(curr_ev.keys())
    new_ids = {ev.ID for ev in new_ev}

    removed_ids = current_ids - new_ids
    added_ids = new_ids - current_ids
    kept_ids = current_ids & new_ids

    # 1. Restore seats for removed events
    for eid in removed_ids:
        ev = curr_ev[eid]
        ev.NumarLocuri += curr_nr
        ev.save()

    # 2. Adjust seats for kept events (delta)
    delta = new_numar - curr_nr
    if delta:
        for eid in kept_ids:
            ev = curr_ev[eid]
            if ev.NumarLocuri < delta:
                raise HTTPException(status_code=409, detail=f"Not enough seats in event {ev.ID}")
            ev.NumarLocuri -= delta
            ev.save()

    # 3. Subtract seats for newly added events
    for ev in new_ev:
        if ev.ID in added_ids:
            if ev.NumarLocuri < new_numar:
                raise HTTPException(status_code=409, detail=f"Not enough seats in event {ev.ID}")
            ev.NumarLocuri -= new_numar
            ev.save()

    return removed_ids, added_ids


def _sync_join_pe(pachet_id: int, removed_ids: Set[int], added_ids: Set[int]):
    if removed_ids:
        Join_PE.delete().where(
            (Join_PE.Pachet_ID == pachet_id) &
            (Join_PE.Eveniment_ID.in_(removed_ids))
        ).execute()

    if added_ids:
        Join_PE.insert_many([
            {"Pachet_ID": pachet_id, "Eveniment_ID": eid}
            for eid in added_ids
        ]).execute()


# -----------------------------------------------------------
# ------------------------- GET -----------------------------
# -----------------------------------------------------------

def list_pachete_filtered(params: PachetQuery) -> List[PachetOut]:
    query = Pachete.select()

    if params.id is not None:
        query = query.where(Pachete.ID == params.id)

    if params.owner is not None:
        query = query.where(Pachete.ID_OWNER == params.owner)

    if params.nume is not None:
        query = query.where(fn.LOWER(Pachete.Nume).contains(params.nume.lower()))

    if params.locatie is not None:
        query = query.where(fn.LOWER(Pachete.Locatie).contains(params.locatie.lower()))

    if params.numarLocuri is not None:
        query = query.where(Pachete.NumarLocuri >= params.numarLocuri)

    return [PachetOut.model_validate(p) for p in query]


# ---------------------------------------------------------
# ----------------------- CREATE --------------------------
# ---------------------------------------------------------

def create_pachet(payload: PachetCreate, id_owner: int) -> PachetOut:
    with db.atomic():
        events = _load_events_for_update(set(payload.event_ids))

        if len(events) < 2:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Add at least 2 events in the event packet"
            )

        min_locuri = min(ev.NumarLocuri for ev in events)
        if payload.numarLocuri > min_locuri:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Not enough seats in one or more events"
            )

        try:
            pachet = Pachete.create(
                ID_OWNER=id_owner, # taken from function parameter
                Nume=payload.nume,
                Locatie=payload.locatie,
                Descriere=payload.descriere,
                NumarLocuri=payload.numarLocuri
            )
        except IntegrityError:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Pachet with this name already exists"
            )

        Join_PE.insert_many([
            {"Pachet_ID": pachet.ID, "Eveniment_ID": ev.ID}
            for ev in events
        ]).execute()

        for ev in events:
            ev.NumarLocuri -= payload.numarLocuri
            ev.save()

        return PachetOut.model_validate(pachet)


# ------------------------------------------------------------
# -------------------- UPDATE / PATCH ------------------------
# ------------------------------------------------------------

def update_pachet(packet: Pachete, payload: PachetUpdate) -> int:
    locked, msg = _pachet_is_locked(packet.ID)
    if locked:
        raise HTTPException(status_code=409, detail=msg)

    with db.atomic():
        current_events = _load_pachet_events(packet.ID)

        new_events = _load_events_for_update(
            set(payload.event_ids)) if payload.event_ids is not None else list(current_events.values())

        new_numar = (payload.numarLocuri if payload.numarLocuri is not None else packet.NumarLocuri)

        removed_ids, added_ids = _apply_seat_changes(
            curr_ev=current_events,
            curr_nr=packet.NumarLocuri,
            new_ev=new_events,
            new_numar=new_numar,
        )

        _sync_join_pe(packet.ID, removed_ids, added_ids)
        update_fields = payload.model_dump(by_alias=True, exclude={"event_ids"}, exclude_none=True)

        if update_fields:
            Pachete.update(**update_fields).where(Pachete.ID == packet.ID).execute()

    return status.HTTP_204_NO_CONTENT




# -------------------------------------------------------------
# ------------------------- DELETE ----------------------------
# -------------------------------------------------------------

def delete_pachet(pachet_id: int) -> Optional[PachetOut]:
    pachet = Pachete.get_or_none(Pachete.ID == pachet_id)
    if not pachet:
        return None

    locked, msg = _pachet_is_locked(pachet_id)
    if locked:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=msg)

    with db.atomic():
        current_events = _load_pachet_events(pachet_id)

        for ev in current_events.values():
            ev.NumarLocuri += pachet.NumarLocuri
            ev.save()

        Join_PE.delete().where(Join_PE.Pachet_ID == pachet_id).execute()

        rep = PachetOut.model_validate(pachet)
        pachet.delete_instance()

    return rep


def delete_pachete() -> List[PachetOut]:
    deleted: List[PachetOut] = []

    for p in Pachete.select():
        try:
            rep = delete_pachet(p.ID)
            if rep:
                deleted.append(rep)
        except HTTPException:
            continue

    return deleted
