import uuid
from datetime import datetime, timezone

from app.core.supabase import engine_client as client


# =========================================================
# BUILDS
# =========================================================
def create_build(build_id: str, project_id: str, spec: dict):
    payload = {
        "id": build_id,
        "project_id": project_id,
        "status": "queued",
        "build_spec": spec,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    try:
        # ✅ FIX: idempotent for Temporal retries
        return (
            client
            .schema("engine")
            .table("builds")
            .upsert(payload, on_conflict="id")
            .execute()
        )
    except Exception as e:
        print(f"[create_build ERROR] {e}")
        raise


def update_build_status(build_id: str, status: str):
    payload = {"status": status}

    if status in ("complete", "failed"):
        payload["completed_at"] = datetime.now(timezone.utc).isoformat()

    try:
        return (
            client
            .schema("engine")
            .table("builds")
            .update(payload)
            .eq("id", build_id)
            .execute()
        )
    except Exception as e:
        print(f"[update_build_status ERROR] {e}")
        raise


# =========================================================
# BUILD SPECS
# =========================================================
def get_next_version(build_id: str) -> int:
    try:
        res = (
            client
            .schema("engine")
            .table("build_specs")
            .select("version")
            .eq("build_id", build_id)
            .order("version", desc=True)
            .limit(1)
            .execute()
        )

        data = res.data
        if not data:
            return 1

        return data[0]["version"] + 1

    except Exception as e:
        print(f"[get_next_version ERROR] {e}")
        raise


def save_build_spec(build_id: str, spec_json: dict):
    version = get_next_version(build_id)

    payload = {
        "id": str(uuid.uuid4()),
        "build_id": build_id,
        "spec_json": spec_json,
        "version": version,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    try:
        return (
            client
            .schema("engine")
            .table("build_specs")
            .insert(payload)
            .execute()
        )
    except Exception as e:
        print(f"[save_build_spec ERROR] {e}")
        raise


# =========================================================
# AGENT RUNS
# =========================================================
def start_agent_run(build_id: str, agent: str):
    run_id = str(uuid.uuid4())

    payload = {
        "id": run_id,
        "build_id": build_id,
        "agent": agent,
        "status": "running",
        "started_at": datetime.now(timezone.utc).isoformat(),
        "completed_at": None,
        "error": None,
    }

    try:
        (
            client
            .schema("engine")
            .table("agent_runs")
            .insert(payload)
            .execute()
        )
        return run_id

    except Exception as e:
        print(f"[start_agent_run ERROR] {agent} -> {e}")
        raise


def finish_agent_run(run_id: str, status: str = "complete", error: str = None):
    payload = {
        "status": status,
        "completed_at": datetime.now(timezone.utc).isoformat(),
        "error": error,
    }

    try:
        return (
            client
            .schema("engine")
            .table("agent_runs")
            .update(payload)
            .eq("id", run_id)
            .execute()
        )
    except Exception as e:
        print(f"[finish_agent_run ERROR] run_id={run_id} -> {e}")
        raise


# =========================================================
# SECURITY SCORES
# =========================================================
def save_security_score(
    build_id: str,
    score: int,
    checks_passed: int = 0,
    checks_failed: int = 0,
):
    payload = {
        "id": str(uuid.uuid4()),
        "build_id": build_id,
        "score": score,
        "checks_passed": checks_passed,
        "checks_failed": checks_failed,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    try:
        return (
            client
            .schema("engine")
            .table("security_scores")
            .insert(payload)
            .execute()
        )
    except Exception as e:
        print(f"[save_security_score ERROR] {e}")
        raise


# =========================================================
# DEPLOYMENTS
# =========================================================
def create_deployment(
    build_id: str,
    url: str,
    subdomain: str,
    status: str,
):
    payload = {
        "id": str(uuid.uuid4()),
        "build_id": build_id,
        "url": url,
        "subdomain": subdomain,
        "status": status,
        "deployed_at": datetime.now(timezone.utc).isoformat(),
    }

    try:
        return (
            client
            .schema("engine")
            .table("deployments")
            .insert(payload)
            .execute()
        )
    except Exception as e:
        print(f"[create_deployment ERROR] {e}")
        raise


# =========================================================
# VERSIONS
# =========================================================
def create_version(
    build_id: str,
    version_num: int,
    artifact_url: str,
):
    payload = {
        "id": str(uuid.uuid4()),
        "build_id": build_id,
        "version_num": version_num,
        "artifact_url": artifact_url,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    try:
        return (
            client
            .schema("engine")
            .table("versions")
            .insert(payload)
            .execute()
        )
    except Exception as e:
        print(f"[create_version ERROR] {e}")
        raise

# more on versions
def list_versions(build_id: str):
    try:
        return (
            client
            .schema("engine")
            .table("versions")
            .select("*")
            .eq("build_id", build_id)
            .order("created_at", desc=True)
            .execute()
        )
    except Exception as e:
        print(f"[list_versions ERROR] {e}")
        raise


def get_version(version_id: str):
    try:
        return (
            client
            .schema("engine")
            .table("versions")
            .select("*")
            .eq("id", version_id)
            .single()
            .execute()
        )
    except Exception as e:
        print(f"[get_version ERROR] {e}")
        raise