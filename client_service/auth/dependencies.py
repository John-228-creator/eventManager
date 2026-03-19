# auth/dependencies.py
import os

from dotenv import load_dotenv
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt, grpc
from protos import auth_pb2, auth_pb2_grpc
from google.protobuf.json_format import MessageToDict

load_dotenv()

AUTH_SERVICE_HOST = os.getenv("AUTH_SERVICE_HOST")
AUTH_SERVICE_PORT = os.getenv("AUTH_SERVICE_PORT")


security = HTTPBearer()
channel = grpc.insecure_channel(f"{AUTH_SERVICE_HOST}:{AUTH_SERVICE_PORT}")
stub = auth_pb2_grpc.AuthServiceStub(channel)

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials

    # 1. Validate token via auth service
    try:
        grpc_request = auth_pb2.ValidateRequest(token=token)
        grpc_response = stub.ValidateToken(grpc_request)
        result = MessageToDict(grpc_response, preserving_proto_field_name=True)

        if not result.get("valid"):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=result.get("message", "Invalid token")
            )
    except grpc.RpcError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=e.details() or "Auth service unavailable"
        )

    # 2️. Decode JWT claims
    try:
        payload = jwt.decode(token, options={"verify_signature": False})
        email = payload["email"]
        role = payload["role"]
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload"
        )

    return {"email": email, "role": role, "token": token}



def require_owner_event(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != auth_pb2.OWNER_EVENT:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Owner event access required"
        )
    return current_user


def require_admin(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != auth_pb2.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user