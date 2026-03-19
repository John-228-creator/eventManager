import time
import bcrypt
from peewee import MySQLDatabase, OperationalError
from dotenv import load_dotenv
from os import getenv

from protos import auth_pb2

load_dotenv()

DATABASE = getenv("DATABASE")
DATABASE_USER = getenv("DATABASE_USER")
DATABASE_PASSWORD = getenv("DATABASE_PASSWORD")
DATABASE_HOST = getenv("DATABASE_HOST")
DATABASE_PORT = int(getenv("DATABASE_PORT", 3306))

ADMIN_EMAIL = getenv("ADMIN_EMAIL")
ADMIN_PASSWORD = getenv("ADMIN_PASSWORD")


db = MySQLDatabase(
    DATABASE,
    user=DATABASE_USER,
    password=DATABASE_PASSWORD,
    host=DATABASE_HOST,
    port=DATABASE_PORT
)



def connect_db(retries=5, delay=3):
    from database.model import Utilizator

    for attempt in range(retries):
        try:
            db.connect(reuse_if_open=True)
            print("Database connected")

            db.create_tables([Utilizator])
            print("Tables ensured")

            init_db()
            return
        except OperationalError as e:
            print(f"Database error ({e}), retrying in {delay}s...")
            time.sleep(delay)

    raise Exception("Could not connect to database")


def init_db():
    """
    Creates the initial admin user if it does not exist.
    Runs once at startup.
    """
    from database.model import Utilizator

    if not ADMIN_EMAIL or not ADMIN_PASSWORD:
        raise Exception("ADMIN_EMAIL and ADMIN_PASSWORD must be set")

    admin_exists = Utilizator.select().where(
        Utilizator.email == ADMIN_EMAIL
    ).exists()

    if admin_exists:
        print("Admin user already exists")
        return

    hashed_password = bcrypt.hashpw(
        ADMIN_PASSWORD.encode(),
        bcrypt.gensalt()
    ).decode()

    Utilizator.create(
        email=ADMIN_EMAIL,
        password=hashed_password,
        role=auth_pb2.ADMIN,
    )

    print("Admin user created")
