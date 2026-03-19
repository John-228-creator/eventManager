from fastapi import FastAPI
import uvicorn
from motor.motor_asyncio import AsyncIOMotorClient
from database.functions import ClientDBFunctions
from routes.routes import init_client_routes
from fastapi.middleware.cors import CORSMiddleware

from dotenv import load_dotenv
from os import getenv


# ------------------------------------------
# ------- Load environment variables -------
# ------------------------------------------

load_dotenv()
MONGO_URI = getenv("MONGO_URI")

if not MONGO_URI:
    raise RuntimeError("MONGO_URI not found in .env file")


# ----------------------------------
# ------ FastAPI Application -------
# ----------------------------------

app = FastAPI(title="Client API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# ------------------------------------
# ------- Database Connection --------
# ------------------------------------


DB_NAME = "client_db"

try:
    mongo_client = AsyncIOMotorClient(MONGO_URI)
    db = mongo_client[DB_NAME]
    collection = db["clients"]
except Exception as e:
    raise RuntimeError(f"Failed to connect to MongoDB: {e}")


# ----------------------------------------------------
# ------ Initialize database functions + routes ------
# ----------------------------------------------------

client_functions = ClientDBFunctions(collection)
client_router = init_client_routes(client_functions)



app.include_router(client_router)


# ---------------------------------
# ---------- Root route -----------
# ---------------------------------

@app.get("/")
async def root():
    return {"status": "running"}


# -----------------------------------------------
# ------------ Uvicorn entrypoint ---------------
# -----------------------------------------------

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
