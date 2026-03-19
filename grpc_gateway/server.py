# auth_gateway.py
from dotenv import load_dotenv
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import grpc, uvicorn, os

from protos import auth_pb2, auth_pb2_grpc
from models.pydantic_models import *
from google.protobuf.json_format import MessageToDict


# ==========================================================
# ================= APP CONFIG =============================
# ==========================================================

app = FastAPI(title="AuthService Gateway")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()

load_dotenv()

AUTH_SERVICE_HOST = os.getenv("AUTH_SERVICE_HOST")
AUTH_SERVICE_PORT = os.getenv("AUTH_SERVICE_PORT")

# gRPC channel
channel = grpc.insecure_channel(f"{AUTH_SERVICE_HOST}:{AUTH_SERVICE_PORT}")
stub = auth_pb2_grpc.AuthServiceStub(channel)


# ==========================================================
# ================= HELPER =================================
# ==========================================================

def get_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    return credentials.credentials


def grpc_call(call):
    try:
        response = call
        return MessageToDict(
            response,
            preserving_proto_field_name=True,
            always_print_fields_with_no_presence=True
        )
    except grpc.RpcError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=e.details() or str(e)
        )


# ==========================================================
# ========================= AUTH ===========================
# ==========================================================

@app.post("/register/client")
def register_client(payload: RegisterClientPayload):
    grpc_request = auth_pb2.RegisterClientRequest(
        email=payload.email,
        password=payload.password,
        nume=payload.nume or "",
        prenume=payload.prenume or "",
        social_media=payload.social_media or {}
    )

    return grpc_call(stub.RegisterClient(grpc_request))


@app.post("/register/owner")
def register_owner(
    payload: RegisterOwnerPayload,
    token: str = Depends(get_token)
):
    grpc_request = auth_pb2.RegisterOwnerRequest(
        token=token,
        email=payload.email,
        password=payload.password
    )

    return grpc_call(stub.RegisterOwner(grpc_request))


@app.post("/login")
def login(payload: LoginPayload):
    grpc_request = auth_pb2.LoginRequest(
        email=payload.email,
        password=payload.password
    )

    return grpc_call(stub.Login(grpc_request))


@app.post("/validate")
def validate(token: str = Depends(get_token)):
    grpc_request = auth_pb2.ValidateRequest(token=token)
    return grpc_call(stub.ValidateToken(grpc_request))


@app.post("/invalidate")
def invalidate(token: str = Depends(get_token)):
    grpc_request = auth_pb2.InvalidateRequest(token=token)
    return grpc_call(stub.InvalidateToken(grpc_request))


# ==========================================================
# ================= GET ====================================
# ==========================================================

@app.get("/clients/{email}")
def get_client(email: str, token: str = Depends(get_token)):
    grpc_request = auth_pb2.GetUserRequest(
        token=token,
        email=email
    )
    return grpc_call(stub.GetClient(grpc_request))


@app.get("/owners/{email}")
def get_owner(email: str, token: str = Depends(get_token)):
    grpc_request = auth_pb2.GetUserRequest(
        token=token,
        email=email
    )
    return grpc_call(stub.GetOwner(grpc_request))


@app.get("/clients")
def get_all_clients(token: str = Depends(get_token)):
    grpc_response = stub.GetAllClients(auth_pb2.AdminRequest(token=token))

    # Ensure it's a dict in the format we expect
    result = MessageToDict(grpc_response, preserving_proto_field_name=True)

    # If users field is missing or empty, always return an empty list instead of None
    if "users" not in result:
        result["users"] = []

    return result


@app.get("/owners")
def get_all_owners(token: str = Depends(get_token)):
    grpc_response = stub.GetAllOwners(auth_pb2.AdminRequest(token=token))
    result = MessageToDict(grpc_response, preserving_proto_field_name=True)
    if "users" not in result:
        result["users"] = []
    return result



# ==========================================================
# ================= DELETE =================================
# ==========================================================

@app.delete("/clients/{email}")
def delete_client(email: str, token: str = Depends(get_token)):
    grpc_request = auth_pb2.DeleteUserRequest(
        token=token,
        email=email
    )
    return grpc_call(stub.DeleteClient(grpc_request))


@app.delete("/owners/{email}")
def delete_owner(email: str, token: str = Depends(get_token)):
    grpc_request = auth_pb2.DeleteUserRequest(
        token=token,
        email=email
    )
    return grpc_call(stub.DeleteOwner(grpc_request))


@app.delete("/clients")
def delete_all_clients(token: str = Depends(get_token)):
    grpc_request = auth_pb2.AdminRequest(token=token)
    return grpc_call(stub.DeleteAllClients(grpc_request))


@app.delete("/owners")
def delete_all_owners(token: str = Depends(get_token)):
    grpc_request = auth_pb2.AdminRequest(token=token)
    return grpc_call(stub.DeleteAllOwners(grpc_request))


# ==========================================================
# ================= PATCH ==================================
# ==========================================================

@app.patch("/owners/password")
def patch_owner_password(
    payload: PatchPasswordPayload,
    token: str = Depends(get_token)
):
    grpc_request = auth_pb2.PatchRequest(
        token=token,
        email=payload.email,
        new_password=payload.new_password
    )

    return grpc_call(stub.PatchOwner(grpc_request))


@app.patch("/clients/password")
def patch_client_password(
    payload: PatchPasswordPayload,
    token: str = Depends(get_token)
):
    grpc_request = auth_pb2.PatchRequest(
        token=token,
        email=payload.email,
        new_password=payload.new_password
    )

    return grpc_call(stub.PatchClient(grpc_request))


# ==========================================================

if __name__ == "__main__":
    uvicorn.run("server:app", host="0.0.0.0", port=8002, reload=True)
