from contextlib import asynccontextmanager
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes import evenimente, pachete, bilete
from database.connection import *

# --------- Database setup -----------

@asynccontextmanager
async def lifespan(app: FastAPI):
    start_db()
    yield
    close_db()

# -------- App definition ---------
app = FastAPI(lifespan=lifespan)

# --------- CORS setup for all origins ---------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# --------- Event routes ---------
app.include_router(evenimente.router)

# -------- Pachet routes ---------
app.include_router(pachete.router)

# --------- Bilet routes ---------
app.include_router(bilete.router)

# ------------------------------------
# ------------ MAIN ENTRY ------------
# ------------------------------------

if __name__ == "__main__":
    if db.is_closed():
        db.connect()
    uvicorn.run(app, host="0.0.0.0", port=8000)
