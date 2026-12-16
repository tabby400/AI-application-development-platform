import json
import os
from datetime import datetime

from app.engine.storage.b2_client import B2Client


BASE_DIR = "artifacts"


def get_b2_client():
    return B2Client()


def save_artifact(build_id: str, agent: str, data: dict, version: int = 1):

    path = os.path.join(BASE_DIR, build_id)
    os.makedirs(path, exist_ok=True)

    file_path = os.path.join(path, f"{agent}.json")

    payload = {
        "build_id": build_id,
        "agent": agent,
        "version": version,
        "timestamp": datetime.utcnow().isoformat(),
        "data": data
    }

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    # SAFE B2 UPLOAD (OK in activity context, NOT workflow)
    try:
        b2 = get_b2_client()

        object_name = f"veyron/{build_id}/{agent}.json"

        b2_url = b2.upload_file(
            file_path=file_path,
            object_name=object_name
        )

    except Exception as e:
        print(f"[B2 UPLOAD ERROR] {agent} -> {e}")
        b2_url = None

    return {
        "local_path": file_path,
        "b2_url": b2_url,
        "object_name": f"veyron/{build_id}/{agent}.json"
    }