import time
from peewee import OperationalError, MySQLDatabase
from dotenv import load_dotenv
from os import getenv


# -------- Database connection and credentials ---------

load_dotenv()

DATABASE = getenv("DATABASE")
DATABASE_USER = getenv("DATABASE_USER")
DATABASE_PASSWORD = getenv("DATABASE_PASSWORD")
DATABASE_HOST = getenv("DATABASE_HOST")
DATABASE_PORT = getenv("DATABASE_PORT")
DATABASE_PORT = int(DATABASE_PORT) if DATABASE_PORT else None


db = MySQLDatabase(database=DATABASE, user=DATABASE_USER, password=DATABASE_PASSWORD, host=DATABASE_HOST, port=DATABASE_PORT)


# ---------------- Startup logic -------------------

def start_db():
    from database.structure import Evenimente, Pachete, Bilete, Join_PE
    # ---- STARTUP LOGIC ----
    print("Starting FastAPI with lifespan...")

    # Try to connect to MySQL with retries
    for i in range(20):
        try:
            if db.is_closed():
                db.connect()
            # Create tables only if they don't exist
            db.create_tables([Evenimente, Pachete, Bilete, Join_PE])
            print("Database connected and tables ensured.")
            break
        except OperationalError as e:
            print(f"MySQL not ready (attempt {i + 1}/20). Retrying...")
            time.sleep(1)
    else:
        raise RuntimeError("Could not connect to the database after multiple attempts.")



# ----------------- SHUTDOWN LOGIC --------------------

def close_db():
    print("Shutting down FastAPI...")
    if not db.is_closed():
        db.close()
        print("DB connection closed.")