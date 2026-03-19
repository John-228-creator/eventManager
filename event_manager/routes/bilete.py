# routes/bilete.py
from fastapi import APIRouter, Response
from database import functions as dbf
from pydantic_models import BiletCreate, BiletQuery
from HATEOAS.bilete import *
from auth.dependencies import *
from routes.evenimente import require_event_owner
from routes.pachete import require_packet_owner

router = APIRouter(prefix="/tickets")


# -------------------------------------------------------------------
# ------------------------------ GET --------------------------------
# -------------------------------------------------------------------

@router.get("", response_model=BileteCollection)
def route_bilete(
    params: BiletQuery = Depends(),
    current_user: dict = Depends(get_current_user)
):
    if (current_user["role"] not in
            {auth_pb2.ADMIN, auth_pb2.OWNER_EVENT, auth_pb2.CLIENT}):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Guests cannot view tickets")

    bilete = dbf.list_bilete_filtered(params, current_user)
    if not bilete:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No tickets found")

    return BileteCollection(data=bilete, links=bilete_collection_links())



# -------------------------------------------------------------------
# ------------ GET TICKETS BASED ON EVENT/PACKET OWNER --------------
# -------------------------------------------------------------------

@router.get("/events/{event_id}/tickets", response_model=List[BiletOut])
def route_event_tickets(
    event_id: int,
    user: dict = Depends(require_owner)
):
    require_event_owner(event_id, user)
    return dbf.get_bilete_by_event(event_id)


@router.get("/event-packets/{packet_id}/tickets", response_model=List[BiletOut])
def route_event_packet_tickets(
    packet_id: int,
    user: dict = Depends(require_owner)
):
    require_packet_owner(packet_id, user)
    return dbf.get_bilete_by_packet(packet_id)


# -------------------------------------------------------------------
# ----------------------------- POST --------------------------------
# -------------------------------------------------------------------

@router.put("/{id}", response_model=BileteCollection)
def route_create_bilet(
    id: int,
    payload: BiletCreate,
    _: dict = Depends(require_client)
):
    created = dbf.create_bilet(payload, id)
    return BileteCollection(
        data=[created],
        links=bilet_created_links(created.cod, created.event_id, created.pachet_id)
    )



# -------------------------------------------------------------------
"""
Can't patch a ticket, either create a new one, or destroy the old one
"""
# -------------------------------------------------------------------



# ------------------------------------------------------------------
# ------------------------- DELETE ALL -----------------------------
# ------------------------------------------------------------------


@router.delete("", response_model=Optional[BileteCollection])
def route_delete_all_bilete(
    response: Response,
    _: dict = Depends(require_admin)
):
    deleted_list = dbf.delete_bilete()
    if not deleted_list:
        response.status_code = status.HTTP_204_NO_CONTENT
        return None
    return BileteCollection(data=deleted_list, links=bilete_collection_links())


# ----------------------------------------------------------------
# ------------------------ DELETE ONE ----------------------------
# ----------------------------------------------------------------


@router.delete("/{cod}", response_model=BileteCollection)
def route_delete_bilet(
    cod: str,
    response: Response,
    _: dict = Depends(require_admin)
):
    deleted = dbf.delete_bilet(cod)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")
    response.status_code = status.HTTP_200_OK
    return BileteCollection(data=[deleted], links=bilet_deleted_links())
