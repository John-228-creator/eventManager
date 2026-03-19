import uuid
from datetime import datetime, UTC

def generate_bilet_cod() -> str:
    ts = datetime.now(UTC).strftime("%Y%m%d%H%M%S")
    shortened_uuid = uuid.uuid4().hex[:8].upper()
    return f"BLT-{ts}-{shortened_uuid}"

