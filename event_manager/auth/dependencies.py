from fastapi import Depends, HTTPException, Header, status
from typing import Optional, Dict
import grpc, jwt, os
from dotenv import load_dotenv
from protos import auth_pb2, auth_pb2_grpc

load_dotenv()

JWT_SECRET = os.getenv("JWT_SECRET")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM")
AUTH_SERVICE_HOST = os.getenv("AUTH_SERVICE_HOST", "localhost")
AUTH_SERVICE_PORT = int(os.getenv("AUTH_SERVICE_PORT", 50051))


def get_current_user(authorization: Optional[str] = Header(None)) -> Optional[Dict]:
    """
    Validates user's token via AuthService gRPC.
    Returns:
      - {"email": ..., "role": ..., "id": ...} if valid
      - None if no token (guest)
    Raises HTTPException if token invalid.
    """
    if authorization is None:
        # No token -> guest access
        return {"role": "guest"}

    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization header")

    token = authorization.split(" ")[1]

    # 1️. Talk to gRPC AuthService
    try:
        with grpc.insecure_channel(f"{AUTH_SERVICE_HOST}:{AUTH_SERVICE_PORT}") as channel:
            stub = auth_pb2_grpc.AuthServiceStub(channel)
            response: auth_pb2.ValidateResponse = stub.ValidateToken(
                auth_pb2.ValidateRequest(token=token)
            )

        if not response.valid:
            raise HTTPException(status_code=401, detail=response.message)

    except grpc.RpcError as e:
        raise HTTPException(status_code=503, detail=f"Auth service unavailable: {e}")


    # 2. Decode JWT locally to extract email/role
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return {"email": payload["email"], "role": payload["role"], "id": payload["id"]}
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token payload")


"""
    Overrides of get_current_user(), used for when we only want to check
    if the current user is of required role (admin/owner/client)
"""

def require_admin(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != auth_pb2.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user



def require_owner(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != auth_pb2.OWNER_EVENT:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Owner event access required"
        )
    return current_user


def require_client(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != auth_pb2.CLIENT:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Client access required"
        )
    return current_user