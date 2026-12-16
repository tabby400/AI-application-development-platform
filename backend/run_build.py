import asyncio
import uuid
from temporalio.client import Client
from app.engine.temporal.workflows import BuildWorkflow


def safe(obj, key, default="unknown"):
    if isinstance(obj, dict):
        return obj.get(key, default)
    return default


async def main():
    client = await Client.connect("localhost:7233")

    build_id = str(uuid.uuid4())
    project_id = str(uuid.uuid4())

    request = {
        "build_id": build_id,
        "project_id": project_id,
        "prompt": (
            "Build a SaaS dashboard with authentication, analytics, "
            "admin panel, PostgreSQL database and email notifications."
        ),
    }

    print("=" * 60)
    print("VEYRON BUILD TEST")
    print("=" * 60)
    print(f"Build ID   : {build_id}")
    print(f"Project ID : {project_id}")
    print("=" * 60)

    result = await client.execute_workflow(
        BuildWorkflow.run,
        args=[request],   # ✅ IMPORTANT FIX
        id=f"build-{build_id}",
        task_queue="veyron-build-queue",
    )

    print("\n" + "=" * 60)
    print("CLEAN PIPELINE REPORT")
    print("=" * 60)

    pipeline = result.get("pipeline", {})

    print("\nSTAGES:")
    print(f"  Architect : {pipeline.get('architect')}")
    print(f"  UI        : {pipeline.get('ui')}")
    print(f"  Backend   : {pipeline.get('backend')}")
    print(f"  Database  : {pipeline.get('database')}")
    print(f"  Security  : {pipeline.get('security')}")
    print(f"  Testing   : {pipeline.get('testing')}")
    print(f"  DevOps    : {pipeline.get('devops')}")

    print("\nFINAL STATUS:")
    print(f"  {result.get('status')}")

    print("\nADDITIONAL INFO:")
    print(f"  Security status : {safe(result.get('security'), 'status')}")
    print(f"  Testing status  : {safe(result.get('testing'), 'status')}")
    print(f"  Coverage        : {safe(result.get('testing'), 'coverage')}%")

    devops = result.get("devops", {})
    if isinstance(devops, dict):
        artifact = devops.get("artifact", {})
        print(f"  Deployment URL  : {artifact.get('url')}")
        print(f"  Deploy status   : {artifact.get('status')}")

    print("\nDONE ✔")


if __name__ == "__main__":
    asyncio.run(main())