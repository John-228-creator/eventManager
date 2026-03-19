from typing import Optional, List, Dict

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorCollection
from pydantic import EmailStr
from pymongo import ReturnDocument

from bilet_cod_generator import generate_bilet_cod
from database.structure import ClientDB
from database.pydantic_model import ClientCreate, ClientQuery, ClientOut, ClientUpdate
import httpx
from fastapi import HTTPException, status
from os import getenv

from routes.routes import EVENT_SERVICE_TICKET_PREFIX
EVENT_SERVICE_HOST = getenv("EVENT_SERVICE")
EVENT_SERVICE_PORT = getenv("EVENT_SERVICE_PORT")


class ClientDBFunctions:
    def __init__(self, collection: AsyncIOMotorCollection):
        self.collection = collection

    # ------------------------------- CREATE ---------------------------------

    async def create_client(self, payload: ClientCreate) -> ClientDB:
        new_client = ClientDB(
            email=str(payload.email),
            nume=payload.nume,
            prenume=payload.prenume,
            social_media=payload.social_media or {},
        )
        await self.collection.insert_one( new_client.to_dict() )
        return new_client

    # -------------------------------- QUERY BUILDER ------------------------------------

    @staticmethod
    def _build_query(query: ClientQuery) -> dict:
        """
        Build a MongoDB filter dict from ClientQuery.
        Supports:
          - Exact match for email (case-insensitive)
          - Case-insensitive partial match for nume and prenume
          - Nested social_media filtering
        """
        mongo_query = {}

        if query.email:
            mongo_query["email"] = str(query.email)

        if query.nume:
            mongo_query["nume"] = {"$regex": f"{query.nume}", "$options": "i"}

        if query.prenume:
            mongo_query["prenume"] = {"$regex": f"{query.prenume}", "$options": "i"}

        if query.social_media:
            for key, value in query.social_media.items():
                mongo_query[f"social_media.{key}"] = value

        return mongo_query


    # ------------------------------------------ GET ---------------------------------------------

    async def get_client(self, email: EmailStr, include_bilete: bool = False) -> Optional[dict]:
        projection = None if include_bilete else {"lista_bilete": 0}
        return await self.collection.find_one({"email": str(email)}, projection=projection)

    async def get_by_fields(self, query: ClientQuery, include_bilete: bool = False) -> List[dict]:
        mongo_query = self._build_query(query)
        projection = None if include_bilete else {"lista_bilete": 0}
        cursor = self.collection.find(mongo_query, projection=projection)
        return await cursor.to_list(length=None)

    async def get_by_id(self, client_id: ObjectId, include_bilete: bool = False) -> Optional[Dict]:
        projection = None if include_bilete else {"lista_bilete": 0}
        return await self.collection.find_one({"_id": client_id}, projection=projection)


    # ---------------------------------------- UPDATE -------------------------------------------

    async def update_by_email(self, email: str, update_data: ClientUpdate) -> Optional[ClientOut]:

        data = update_data.model_dump(exclude_none=True)

        if not data:
            return None  # nothing to update

        update_dict = {}

        # Atomic merge for social_media
        if "social_media" in data:
            for platform, handle in data["social_media"].items():
                update_dict[f"social_media.{platform}"] = handle

        # Normal fields
        for field, value in data.items():
            if field != "social_media":
                update_dict[field] = value

        updated_client = await self.collection.find_one_and_update(
            {"email": email}, {"$set": update_dict}, return_document=ReturnDocument.AFTER
        )

        if not updated_client:
            return None

        return ClientOut(**updated_client)

    # ---------------------------------------- DELETE -------------------------------------------

    async def delete_by_fields(self, query: ClientQuery) -> int:
        mongo_query = self._build_query(query)
        result = await self.collection.delete_many(mongo_query)
        return result.deleted_count


    # ------------------------------------ CUMPARARE BILET --------------------------------------

    """
    Function used to buy tickets, call EventService for ticket creation
    COD is created here and sent as path parameter to EventService, to 
    highlight the fact that we can use PUT commands to create resources
    """

    async def add_bilet(self, email: EmailStr, payload: Dict, token: str):
        cod_bilet = generate_bilet_cod()

        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

        async with httpx.AsyncClient() as client:
            r = await client.put(
                f"http://{EVENT_SERVICE_HOST}:{EVENT_SERVICE_PORT}/{EVENT_SERVICE_TICKET_PREFIX}/{cod_bilet}",
                json=payload,
                headers=headers
            )

        if r.status_code not in (200, 201, 204):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail=f"Nu s-a putut crea biletul: {r.text}"
            )

        # trust local COD
        await self.collection.update_one(
            {"email": str(email)},
            {"$addToSet": {"lista_bilete": cod_bilet}}
        )

        client_data = await self.get_client(email, include_bilete=True)
        if client_data and client_data.get("lista_bilete"):
            client_data["lista_bilete"] = [str(c) for c in client_data["lista_bilete"]]

        return client_data or {}

    # ------------------- DELETE ALL -------------------

    async def delete_all_clients(self) -> int:
        result = await self.collection.delete_many({})
        return result.deleted_count
