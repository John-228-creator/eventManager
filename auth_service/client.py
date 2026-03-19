import grpc
import os
from dotenv import load_dotenv
from protos import auth_pb2, auth_pb2_grpc

load_dotenv()

# Admin credentials (already created at startup)
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")

# Client data to be REGISTERED
CLIENT_EMAIL = "client_test2@example.com"
CLIENT_PASSWORD = "clientpass1234"
CLIENT_NUME = "Popescu"
CLIENT_PRENUME = "Ion"
CLIENT_SOCIAL_MEDIA = {
    "instagram": "ion.popescu",
    "telegram": "@ion_popescu"
}


def run():
    channel = grpc.insecure_channel("localhost:50051")
    stub = auth_pb2_grpc.AuthServiceStub(channel)

    # ---------------- REGISTER CLIENT ----------------
    print("\n--- REGISTER CLIENT USER (FULL PAYLOAD) ---")
    register_response = stub.Register(
        auth_pb2.RegisterRequest(
            email=CLIENT_EMAIL,
            password=CLIENT_PASSWORD,
            nume=CLIENT_NUME,
            prenume=CLIENT_PRENUME,
            social_media=CLIENT_SOCIAL_MEDIA
        )
    )
    print(register_response)

    # ---------------- LOGIN AS ADMIN ----------------
    print("\n--- LOGIN AS ADMIN ---")
    admin_login = stub.Login(
        auth_pb2.LoginRequest(
            email=ADMIN_EMAIL,
            password=ADMIN_PASSWORD
        )
    )
    print(admin_login)

    if not admin_login.token:
        print("Admin login failed, stopping.")
        return

    admin_token = admin_login.token

    # ---------------- LOGIN AS CLIENT ----------------
    print("\n--- LOGIN AS CLIENT ---")
    client_login = stub.Login(
        auth_pb2.LoginRequest(
            email=CLIENT_EMAIL,
            password=CLIENT_PASSWORD
        )
    )
    print(client_login)

    if not client_login.token:
        print("Client login failed, stopping.")
        return

    client_token = client_login.token

    # ---------------- INVALIDATE TOKENS ----------------
    print("\n--- INVALIDATE ADMIN TOKEN ---")
    print(
        stub.InvalidateToken(
            auth_pb2.InvalidateRequest(token=admin_token)
        )
    )

    print("\n--- INVALIDATE CLIENT TOKEN ---")
    print(
        stub.InvalidateToken(
            auth_pb2.InvalidateRequest(token=client_token)
        )
    )

    # ---------------- VALIDATE AFTER INVALIDATION ----------------
    print("\n--- VALIDATE ADMIN TOKEN AFTER INVALIDATION ---")
    print(
        stub.ValidateToken(
            auth_pb2.ValidateRequest(token=admin_token)
        )
    )

    print("\n--- VALIDATE CLIENT TOKEN AFTER INVALIDATION ---")
    print(
        stub.ValidateToken(
            auth_pb2.ValidateRequest(token=client_token)
        )
    )


if __name__ == "__main__":
    run()
