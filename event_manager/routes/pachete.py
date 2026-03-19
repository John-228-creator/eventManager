from fastapi import APIRouter, Response, Path
from auth.dependencies import *
from database import functions as dbf
from database.functions import to_bilet_out
from database.structure import *
from pydantic_models import PachetCreate, PachetQuery, BiletOut, PachetUpdate
from HATEOAS.pachete import *

router = APIRouter(prefix="/event-packets")


# -------------------------------------------------------------------
# ---------------------------- HELPER -------------------------------
# -------------------------------------------------------------------

def require_packet_owner(pachet_id: int, user: dict) -> Pachete:
    pachet = Pachete.get_or_none(Pachete.ID == pachet_id)
    if not pachet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event packet not found",
        )

    if pachet.ID_OWNER != user["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not the event packet owner",
        )

    return pachet


# -------------------------------------------------------------------
# ------------------------------ GET --------------------------------
# -------------------------------------------------------------------

@router.get("", response_model=PacheteCollection)
def route_pachete(params: PachetQuery = Depends()):
    pachete = dbf.list_pachete_filtered(params)

    return PacheteCollection(data=pachete, links=pachete_collection_links() )



@router.get("/{id}/tickets", response_model=List[BiletOut])
def route_pachet_tickets(
    id: int = Path(...),
    user = Depends(require_owner)
):
    require_packet_owner(id, user)
    return [to_bilet_out(b) for b in Bilete.select().where(Bilete.Pachet_ID == id)]


# ------------------------------------------------------------------
# ----------------------------- POST -------------------------------
# ------------------------------------------------------------------

@router.post("", response_model=PacheteCollection)
def route_create_pachet(
    payload: PachetCreate,
    user: dict = Depends(require_owner)
):
    created = dbf.create_pachet(payload, user["id"])
    return PacheteCollection(data=[created], links=pachet_created_links(created.id))


# ------------------------------------------------------------------
# ---------------------------- PATCH -------------------------------
# ------------------------------------------------------------------

@router.patch("/{id}", response_model=None, status_code=status.HTTP_204_NO_CONTENT)
def route_update_pachet(
    payload: PachetUpdate,
    id: int = Path(..., ge=1),
    user: dict = Depends(require_owner),
):
    packet = require_packet_owner(id, user)
    dbf.update_pachet(packet=packet, payload=payload)
    return None



# ----------------------------------------------------------------------------
# -------------------------------- DELETE ------------------------------------
# ----------------------------------------------------------------------------


@router.delete("", response_model=Optional[PacheteCollection])
def route_delete_all_packets(
    response: Response = None,
    _: dict = Depends(require_admin)
):
    deleted_list = dbf.delete_pachete()
    if not deleted_list:
        response.status_code = status.HTTP_204_NO_CONTENT
        return None
    response.status_code = status.HTTP_200_OK

    return PacheteCollection(data=deleted_list, links=pachete_collection_links())



@router.delete("/{id}", response_model=Optional[PacheteCollection])
def route_delete_packet(
    id: int = Path(..., ge=1),
    response: Response = None,
    user: dict = Depends(get_current_user)
):
    role = user["role"]

    # -------------- Admin can delete event-packet freely -------------
    if role not in {auth_pb2.ADMIN, auth_pb2.OWNER_EVENT}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can't delete this event packet")

    # -------------- Owner must own the event-packet -------------
    if role == auth_pb2.OWNER_EVENT:
        require_packet_owner(id, user)

    deleted = dbf.delete_pachet(id)

    if deleted is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event packet not found")
    response.status_code = status.HTTP_200_OK

    return PacheteCollection(data=[deleted], links=pachet_deleted_links())