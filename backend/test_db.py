from app.engine.db.repository import (
    create_build,
    save_build_spec,
    start_agent_run,
    finish_agent_run
)

import uuid

build_id = str(uuid.uuid4())
project_id = str(uuid.uuid4())  # fake project UUID for testing

spec = {
    "prompt": "test db write",
    "build_id": build_id,
    "stack": {
        "backend": "FastAPI"
    }
}

print("\n--- CREATE BUILD ---")
print(create_build(build_id, project_id, spec).data)

print("\n--- SAVE BUILD SPEC ---")
print(save_build_spec(build_id, spec).data)

print("\n--- START AGENT ---")
print(start_agent_run(build_id, "database").data)

print("\n--- FINISH AGENT ---")
print(finish_agent_run(build_id, "database", "complete").data)

print("\nDONE")