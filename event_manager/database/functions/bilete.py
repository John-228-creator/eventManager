# database/functions/bilete.py

from typing import List, Optional
from fastapi import HTTPException, status

from database.connection import db
from protos import auth_pb2
from pydantic_models import BiletCreate, BiletOut, BiletQuery
from database.structure import Evenimente, Pachete, Bilete


# ---------------------------------------------------------------
# ------------------ Helper: model -> Pydantic ------------------
# ---------------------------------------------------------------

def to_bilet_out(b: Bilete) -> BiletOut:
    return BiletOut(
        cod=b.COD,
        pachet_id=b.Pachet_ID.ID if b.Pachet_ID else None,
        event_id=b.Eveniment_ID.ID if b.Eveniment_ID else None,
        client_id=b.Client_ID
    )


# -------------------------------------------------------
# --------------------- GET / LIST ----------------------
# -------------------------------------------------------

def list_bilete_filtered(params: BiletQuery, user: dict) -> List[BiletOut]:
    query = Bilete.select()

    role = user["role"]
    if role == auth_pb2.CLIENT:
        query = query.where(Bilete.Client_ID == user["id"])

    # Apply filters
    if params.cod:
        query = query.where(Bilete.COD == params.cod)
    if params.pachet_id:
        query = query.where(Bilete.Pachet_ID == params.pachet_id)
    if params.event_id:
        query = query.where(Bilete.Eveniment_ID == params.event_id)
    if params.client_id:
        query = query.where(Bilete.Client_ID == params.client_id)

    return [to_bilet_out(b) for b in query]


def get_bilete_by_event(event_id: int) -> List[BiletOut]:
    return [to_bilet_out(b) for b in Bilete.select().where(Bilete.Eveniment_ID == event_id)]

def get_bilete_by_packet(packet_id: int) -> List[BiletOut]:
    return [to_bilet_out(b) for b in Bilete.select().where(Bilete.Pachet_ID == packet_id)]


# ---------------------------------------------------------
# ------------------ CREATE / POST ------------------------
# ---------------------------------------------------------

def create_bilet(payload: BiletCreate, ticket_id: int) -> BiletOut:
    if bool(payload.pachet_id is None) == bool(payload.event_id is None):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide exactly one of pachet_id or event_id"
        )

    with db.atomic():
        # ----------------------------------- Buy a PACHET ---------------------------------------
        if payload.pachet_id:
            pachet = Pachete.get_or_none(Pachete.ID == payload.pachet_id)
            if not pachet:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pachet not found")
            if pachet.NumarLocuri <= 0:
                raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Pachet sold out")
            pachet.NumarLocuri -= 1
            pachet.save()
            bilet = Bilete.create(COD=ticket_id, Pachet_ID=pachet, Client_ID=payload.client_id)
        # ------------------------------------ Buy an EVENT -------------------------------------
        else:
            event = Evenimente.get_or_none(Evenimente.ID == payload.event_id)
            if not event:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")
            if event.NumarLocuri <= 0:
                raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Event sold out")
            event.NumarLocuri -= 1
            event.save()
            bilet = Bilete.create(COD=ticket_id, Eveniment_ID=event, Client_ID=payload.client_id)

    return to_bilet_out(bilet)



# ------------------------------------------------------
# ---------------------- DELETE ------------------------
# ------------------------------------------------------

def delete_bilet(cod: str) -> Optional[BiletOut]:
    bilet = Bilete.get_or_none(Bilete.COD == cod)
    if not bilet:
        return None

    with db.atomic():
        # Restore seat
        if bilet.Pachet_ID:
            pachet = bilet.Pachet_ID
            pachet.NumarLocuri += 1
            pachet.save()

        elif bilet.Eveniment_ID:
            event = bilet.Eveniment_ID
            event.NumarLocuri += 1
            event.save()

        rep = to_bilet_out(bilet)
        bilet.delete_instance()

    return rep


def delete_bilete() -> List[BiletOut]:
    reps: List[BiletOut] = []

    for b in Bilete.select():
        rep = delete_bilet(b.COD)
        if rep:
            reps.append(rep)

    return reps
