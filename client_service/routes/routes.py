import os

from bson.errors import InvalidId
from dotenv import load_dotenv
from fastapi import APIRouter, Query, Body, Depends, Request
import json

from database.functions import *
from database.pydantic_model import ClientUpdate
from database.structure import ClientDB
from hateoas import *
from auth.dependencies import get_current_user, require_admin
from protos import auth_pb2
from typing import TYPE_CHECKING


load_dotenv()

AUTH_SERVICE_GATEWAY_HOST = os.getenv("AUTH_SERVICE_GATEWAY_HOST")
AUTH_SERVICE_GATEWAY_PORT = os.getenv("AUTH_SERVICE_GATEWAY_PORT")

EVENT_SERVICE_HOST = os.getenv("EVENT_SERVICE_HOST")
EVENT_SERVICE_PORT = os.getenv("EVENT_SERVICE_PORT")

EVENT_SERVICE_TICKET_PREFIX = "tickets"

router = APIRouter(prefix="/clients", tags=["Clients"])

if TYPE_CHECKING:
    from database.functions import ClientDBFunctions


def init_client_routes(db: "ClientDBFunctions"):

    # ---------------------------- CREATE ------------------------------
    @router.post("", response_model=ClientOutHATEOAS)
    async def create_client(client: ClientCreate):
        if await db.get_client(client.email):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Client already exists")

        client_created: ClientDB = await db.create_client(client)

        return ClientOutHATEOAS(
            **client_created.to_dict(),
            links=generate_client_links(client_created.email),
        )

    # ------------------------ GET ALL / FILTERED ----------------------

    @router.get("", response_model=List[ClientOutHATEOAS])
    async def get_clients(
        query: ClientQuery = Depends(),
        _: dict = Depends(require_admin)
    ):
        """
        Get clients filtered by optional query parameters.
        Only admins can access this endpoint.
        """

        # Include bilete for admins only, but route just for admin, so make it true
        clients_db = await db.get_by_fields(query, include_bilete=True)

        return [
            ClientOutHATEOAS(**c, links=generate_client_links(email=c["email"]))
            for c in clients_db
        ]

    # ------------------------ GET BY MONGO _ID --------------------------
    @router.get("/{client_id}", response_model=ClientOutHATEOAS)
    async def get_client_by_id(
        client_id: str,
        current_user: dict = Depends(get_current_user),
    ):
        # Validate ObjectId format
        try:
            obj_id = ObjectId(client_id)
        except InvalidId:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid Mongo ObjectId format"
            )

        # might need remakes, admin can access client, but owner maybe should prove
        # that they have the right to acess client data (client bought ticket at owner's event)
        # Actually, a ticket has the event/packet id, and by doing a GET on
        # {EVENT_SERVICE_HOST}:{EVENT_SERVICE_PORT}/{prefix}/{event/(packet)_id},
        # we could retrieve the owmer id, check with owner_id from current_user["id"]

        include_bilete = current_user["role"] in {auth_pb2.ADMIN, auth_pb2.OWNER_EVENT}

        client_data = await db.get_by_id(obj_id, include_bilete)

        if not client_data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Client not found")

        # Convert ObjectId to string
        client_data["_id"] = str(client_data["_id"])

        return ClientOutHATEOAS(
            **client_data,
            links=generate_client_links(email=client_data["email"])
        )


    # ---------------------- GET CURRENT USER -----------------------
    @router.get("/me", response_model=ClientMeOutHATEOAS)
    async def get_me(current_user: dict = Depends(get_current_user)):
        email = current_user["email"]
        role = current_user["role"]

        if role == auth_pb2.UNKNOWN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admins or client can access this resource"
            )

        elif role == auth_pb2.ADMIN:
            return ClientMeOutHATEOAS(
                email=email,
                nume=None,
                prenume=None,
                social_media=None,
                lista_bilete=[],
                role=role,
                links=generate_admin_links()
            )

        elif role == auth_pb2.OWNER_EVENT:
            return ClientMeOutHATEOAS(
                email=email,
                nume=None,
                prenume=None,
                social_media=None,
                lista_bilete=[],
                role=role,
                links=generate_owner_event_links(email=email)
            )

        elif role == auth_pb2.CLIENT:
            client_data = await db.get_client(email)

            if not client_data:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Client not found")

            return ClientMeOutHATEOAS(
                **client_data,
                role=role,
                links=generate_client_links(email)
            )

        return None


    # -------------------------------------- UPDATE ------------------------------------------

    @router.patch("/{email}", response_model=ClientOut)
    async def update_client(
        email: str,
        data: ClientUpdate,
        _: dict = Depends(get_current_user),
    ):
        updated = await db.update_by_email(email, data)

        if not updated:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Client not found or nothing to update"
            )

        return updated

    # --------------------------------- DELETE ------------------------------------

    @router.delete("", response_model=dict)
    async def delete_clients(
        request: Request,
        email: Optional[EmailStr] = Query(None),
        nume: Optional[str] = Query(None),
        prenume: Optional[str] = Query(None),
        social_media: Optional[str] = Query(None),
        _: dict = Depends(require_admin),
    ):
        # ---------------- Parse social_media ----------------
        try:
            social_media_dict = json.loads(social_media) if social_media else None
        except json.JSONDecodeError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid social_media JSON",
            )

        query_data = ClientQuery(
            email=email,
            nume=nume,
            prenume=prenume,
            social_media=social_media_dict,
        )

        # ---------------- Fetch clients (include tickets) ----------------
        clients = await db.get_by_fields(query_data, include_bilete=True)

        if not clients:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No matching clients found to delete",
            )

        authorization_header = request.headers.get("Authorization")

        async with httpx.AsyncClient(timeout=10.0) as http_client:

            for c in clients:
                client_email = c["email"]

                # -------- 1️. Delete tickets from Event Service --------
                for ticket_code in c.get("lista_bilete", []):
                    ticket_response = await http_client.delete(
                        f"http://{EVENT_SERVICE_HOST}:{EVENT_SERVICE_PORT}/{EVENT_SERVICE_TICKET_PREFIX}/{ticket_code}",
                        headers={"Authorization": authorization_header}
                        if authorization_header else {},
                    )

                    if ticket_response.status_code != status.HTTP_200_OK:
                        raise HTTPException(
                            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Failed to delete ticket {ticket_code}",
                        )

                # -------- 2. Delete from Auth Service (gRPC Gateway) --------
                auth_response = await http_client.delete(
                    f"http://{AUTH_SERVICE_GATEWAY_HOST}:{AUTH_SERVICE_GATEWAY_PORT}/clients/{client_email}",
                    headers={"Authorization": authorization_header}
                    if authorization_header else {},
                )

                if auth_response.status_code != status.HTTP_200_OK:
                    raise HTTPException(
                        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                        detail=f"Failed to delete auth entry for {client_email}",
                    )

        # -------- 3️. Delete clients from MongoDB --------
        deleted_count = await db.delete_by_fields(query_data)

        return {
            "status": "deleted",
            "deleted": deleted_count,
            "links": generate_admin_links(),
        }


    # ---------------------------- ADD BILET --------------------------------

    @router.post("/{email}/ticket", response_model=ClientOutHATEOAS)
    async def add_bilet(
        payload: Dict = Body(...),
        current_user: dict = Depends(get_current_user),
    ):
        email = current_user["email"]
        token = current_user["token"]

        client_data = await db.get_client(email)
        if not client_data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Client not found")

        # Inject MongoDB _id as string into payload
        payload["Client_ID"] = str(client_data["_id"])
        print( str(client_data["_id"]) )

        updated_client = await db.add_bilet(email, payload, token)

        return ClientOutHATEOAS(
            **updated_client,
            links=generate_client_links( str(email) ),
        )

    return router
