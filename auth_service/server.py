import grpc, jwt, os, redis, httpx, re

from concurrent import futures
from peewee import IntegrityError, DoesNotExist

from protos import auth_pb2_grpc
from database.model import Utilizator
from database.database import *

load_dotenv()

# ================= CONFIG =================

JWT_SECRET = os.getenv("JWT_SECRET")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM")
JWT_EXP_DELTA_SECONDS = int(os.getenv("JWT_EXP_DELTA_SECONDS"))

CLIENT_SERVICE_HOST = os.getenv("CLIENT_SERVICE_HOST")
CLIENT_SERVICE_PORT = int(os.getenv("CLIENT_SERVICE_PORT"))

REDIS_HOST = os.getenv("REDIS_HOST")
REDIS_PORT = int(os.getenv("REDIS_PORT"))

AUTH_SERVICE_PORT = os.getenv("AUTH_SERVICE_PORT")

EMAIL_REGEX = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

# ================= REDIS =================

pool = redis.ConnectionPool(
    host=REDIS_HOST,
    port=REDIS_PORT,
    decode_responses=True
)
redis_client = redis.Redis(connection_pool=pool)

# ================= HELPERS =================

def validate_email(email):
    if not re.match(EMAIL_REGEX, email):
        raise Exception("Invalid email format")

def validate_password(password):
    if len(password) < 6:
        raise Exception("Password must be at least 6 characters")

def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

def decode_token(token):
    if redis_client.get(token):
        raise Exception("Token invalidated")
    return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])

def require_admin(payload):
    if payload["role"] != auth_pb2.ADMIN:
        raise Exception("Admin only")

def require_self_or_admin(payload, email):
    if payload["role"] == auth_pb2.ADMIN:
        return
    if payload["email"] != email:
        raise Exception("Forbidden")

def build_user_message(user, profile=None):
    return auth_pb2.User(
        id=user.id,
        email=user.email,
        role=user.role,
        nume=profile.get("nume", "") if profile else "",
        prenume=profile.get("prenume", "") if profile else "",
        social_media=profile.get("social_media", {}) if profile else {}
    )

# ================= INTERNAL PASSWORD PATCH =================

def _patch_password(request, expected_role):
    try:
        payload = decode_token(request.token)
        require_self_or_admin(payload, request.email)

        user = Utilizator.get(Utilizator.email == request.email)

        if user.role != expected_role:
            raise Exception("Invalid role for this operation")

        validate_password(request.new_password)

        user.password = hash_password(request.new_password)
        user.save()

        return auth_pb2.PatchResponse(success=True, message="Password updated")

    except Exception as e:
        return auth_pb2.PatchResponse(success=False, message=str(e))


# =========================================================
# ===================== AUTH SERVICE ======================
# =========================================================


class AuthService(auth_pb2_grpc.AuthServiceServicer):

    # ================= REGISTER CLIENT =================

    def RegisterClient(self, request, context):
        try:
            validate_email(request.email)
            validate_password(request.password)

            with db.atomic():
                user = Utilizator.create(
                    email=request.email,
                    password=hash_password(request.password),
                    role=auth_pb2.CLIENT
                )

                payload = {
                    "email": request.email,
                    "nume": request.nume or None,
                    "prenume": request.prenume or None,
                    "social_media": dict(request.social_media) if request.social_media else None
                }

                with httpx.Client(timeout=20.0) as client:
                    r = client.post(
                        f"http://{CLIENT_SERVICE_HOST}:{CLIENT_SERVICE_PORT}/clients",
                        json=payload
                    )

                if r.status_code not in (200, 201):
                    raise Exception("ClientService error")

            return auth_pb2.RegisterClientResponse(success=True, message="Client registered")

        except IntegrityError:
            return auth_pb2.RegisterClientResponse(success=False, message="Email exists")
        except Exception as e:
            return auth_pb2.RegisterClientResponse(success=False, message=str(e))

    # ================= REGISTER OWNER =================

    def RegisterOwner(self, request, context):
        try:
            payload = decode_token(request.token)
            require_admin(payload)

            validate_email(request.email)
            validate_password(request.password)

            user = Utilizator.create(
                email=request.email,
                password=hash_password(request.password),
                role=auth_pb2.OWNER_EVENT
            )

            return auth_pb2.RegisterOwnerResponse(
                success=True,
                message="Owner registered",
                id=user.id
            )

        except IntegrityError:
            return auth_pb2.RegisterOwnerResponse(success=False, message="Email exists", id=0)
        except Exception as e:
            return auth_pb2.RegisterOwnerResponse(success=False, message=str(e), id=0)

    # ================= LOGIN =================

    def Login(self, request, context):
        try:
            user = Utilizator.get(Utilizator.email == request.email)

            if not bcrypt.checkpw(request.password.encode(), user.password.encode()):
                raise Exception("Invalid credentials")

            payload = {
                "email": user.email,
                "role": user.role,
                "id": user.id,
                "exp": int(time.time()) + JWT_EXP_DELTA_SECONDS
            }

            token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

            return auth_pb2.LoginResponse(
                token=token,
                role=user.role,
                id=user.id,
                error=""
            )

        except DoesNotExist as e:
            return auth_pb2.LoginResponse(token="", role=0, id=0, error="User not found")

        except Exception as e:
            return auth_pb2.LoginResponse(token="", role=0, id=0, error=str(e))

    # ================= VALIDATE TOKEN =================

    def ValidateToken(self, request, context):
        try:
            decode_token(request.token)
            return auth_pb2.ValidateResponse(valid=True, message="Valid")
        except Exception as e:
            return auth_pb2.ValidateResponse(valid=False, message=str(e))

    # ================= INVALIDATE TOKEN =================

    def InvalidateToken(self, request, context):
        try:
            payload = jwt.decode(request.token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
            exp = payload.get("exp", int(time.time()) + 60)
            ttl = max(exp - int(time.time()), 1)
            redis_client.setex(request.token, ttl, "blacklisted")
            return auth_pb2.InvalidateResponse(success=True)
        except jwt.InvalidTokenError:
            return auth_pb2.InvalidateResponse(success=True)

    # ================= GET CLIENT =================

    def GetClient(self, request, context):
        try:
            payload = decode_token(request.token)
            require_self_or_admin(payload, request.email)

            user = Utilizator.get(Utilizator.email == request.email)
            if user.role != auth_pb2.CLIENT:
                raise Exception("Not a client")

            with httpx.Client(timeout=20.0) as client:
                r = client.get(
                    f"http://{CLIENT_SERVICE_HOST}:{CLIENT_SERVICE_PORT}/clients",
                    params={"email": user.email},
                    headers={"Authorization": f"Bearer {request.token}"}
                )

            profile = {}
            if r.status_code == 200:
                data = r.json()
                if isinstance(data, list):
                    profile = data[0] if data else {}
                elif isinstance(data, dict):
                    profile = data


            return auth_pb2.GetUserResponse(
                success=True, message="OK", user=build_user_message(user, profile)
            )

        except Exception as e:
            return auth_pb2.GetUserResponse(success=False, message=str(e))


    def GetAllClients(self, request, context):
        try:
            payload = decode_token(request.token)
            require_admin(payload)

            users = Utilizator.select().where(
                Utilizator.role == auth_pb2.CLIENT
            )

            result = []

            with httpx.Client(timeout=20.0) as client:
                for user in users:
                    r = client.get(
                        f"http://{CLIENT_SERVICE_HOST}:{CLIENT_SERVICE_PORT}/clients",
                        params={"email": user.email},
                        headers={"Authorization": f"Bearer {request.token}"}
                    )

                    profile = {}
                    if r.status_code == 200:
                        data = r.json()
                        if isinstance(data, list):
                            profile = data[0] if data else {}
                        elif isinstance(data, dict):
                            profile = data

                    result.append(build_user_message(user, profile))

            return auth_pb2.GetUsersResponse(success=True, message="OK", users=result)

        except Exception as e:
            return auth_pb2.GetUsersResponse(success=False, message=str(e))


    # ================= GET OWNER =================

    def GetOwner(self, request, context):
        try:
            payload = decode_token(request.token)
            require_self_or_admin(payload, request.email)

            user = Utilizator.get(Utilizator.email == request.email)
            if user.role != auth_pb2.OWNER_EVENT:
                raise Exception("Not an owner")

            return auth_pb2.GetUserResponse(
                success=True, message="OK", user=build_user_message(user)
            )

        except Exception as e:
            return auth_pb2.GetUserResponse(success=False, message=str(e))


    def GetAllOwners(self, request, context):
        try:
            payload = decode_token(request.token)
            require_admin(payload)

            users = Utilizator.select().where(Utilizator.role == auth_pb2.OWNER_EVENT)

            result = [build_user_message(user) for user in users]

            return auth_pb2.GetUsersResponse(success=True, message="OK", users=result)

        except Exception as e:
            return auth_pb2.GetUsersResponse(success=False, message=str(e))


    # ================= DELETE CLIENT =================

    def DeleteClient(self, request, context):
        try:
            payload = decode_token(request.token)
            require_self_or_admin(payload, request.email)

            user = Utilizator.get(Utilizator.email == request.email)
            if user.role != auth_pb2.CLIENT:
                raise Exception("Not a client")

            user.delete_instance()
            return auth_pb2.DeleteResponse(success=True, message="Client deleted")

        except Exception as e:
            return auth_pb2.DeleteResponse(success=False, message=str(e))


    def DeleteAllClients(self, request, context):
        try:
            payload = decode_token(request.token)
            require_admin(payload)

            Utilizator.delete().where(Utilizator.role == auth_pb2.CLIENT).execute()

            return auth_pb2.DeleteResponse(success=True, message="All clients deleted")

        except Exception as e:
            return auth_pb2.DeleteResponse(success=False, message=str(e))


    # ================= DELETE OWNER =================

    def DeleteOwner(self, request, context):
        try:
            payload = decode_token(request.token)
            require_self_or_admin(payload, request.email)

            user = Utilizator.get(Utilizator.email == request.email)
            if user.role != auth_pb2.OWNER_EVENT:
                raise Exception("Not an owner")

            user.delete_instance()

            return auth_pb2.DeleteResponse(success=True, message="Owner deleted")

        except Exception as e:
            return auth_pb2.DeleteResponse(success=False, message=str(e))


    def DeleteAllOwners(self, request, context):
        try:
            payload = decode_token(request.token)
            require_admin(payload)

            Utilizator.delete().where(Utilizator.role == auth_pb2.OWNER_EVENT).execute()

            return auth_pb2.DeleteResponse(success=True, message="All owners deleted")

        except Exception as e:
            return auth_pb2.DeleteResponse(success=False, message=str(e))


    # ================= PATCH OWNER =================

    def PatchOwner(self, request, context):
        return _patch_password(request, auth_pb2.OWNER_EVENT)

    # ================= PATCH CLIENT =================

    def PatchClient(self, request, context):
        return _patch_password(request, auth_pb2.CLIENT)


# ================= SERVER START =================

def serve():
    connect_db()

    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    auth_pb2_grpc.add_AuthServiceServicer_to_server(AuthService(), server)
    server.add_insecure_port(f"[::]:{AUTH_SERVICE_PORT}")

    print(f"AuthService running on port {AUTH_SERVICE_PORT}")
    server.start()
    server.wait_for_termination()


if __name__ == "__main__":
    serve()
