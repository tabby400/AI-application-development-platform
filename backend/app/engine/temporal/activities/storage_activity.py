import os
import json
from temporalio import activity
from app.engine.storage.artifacts import build_final_payload


BASE_DIR = "artifacts"


@activity.defn
async def save_final_project_activity(build_id: str, assembled: dict):

    base_dir = os.path.join(BASE_DIR, "final")
    os.makedirs(base_dir, exist_ok=True)

    file_path = os.path.join(base_dir, f"{build_id}_final.json")

    payload = build_final_payload(build_id, assembled)

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    return {
        "path": file_path,
        "status": "saved"
    }