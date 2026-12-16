from fastapi import APIRouter, HTTPException, Path

from app.engine.db.repository import (
    list_versions,
    get_version,
)

router = APIRouter(
    prefix="/versions",
    tags=["Versions"],
)


@router.get(
    "/{build_id}",
    summary="This lists the  build versions",
    description="""
Retrieve all saved versions for a completed build.

Each successful build is automatically saved as a version snapshot that can
later be restored.
""",
    response_description="List of saved versions for the specified build.",
)
def get_versions(
    build_id: str = Path(
        ...,
        description="Unique identifier of the build whose saved versions should be retrieved.",
        examples="build-231b7643-b96e-4a63-af4d-d60b0a21be4a",
    )
):
    result = list_versions(build_id)
    return result.data


@router.post(
    "/{version_id}/restore",
    summary="Restore a previous build version",
    description="""
Restore a previously saved version of a completed build.

This endpoint currently validates that the requested version exists and
returns its information. In a future release, it will trigger a Temporal
workflow to redeploy the selected version.
""",
    response_description="Details of the version selected for restoration.",
)
async def restore_version(
    version_id: str = Path(
        ...,
        description="Unique identifier of the version to restore.",
        examples="771b52ff-4a53-4d32-a216-2e08e0eb4c47",
    )
):
    version = get_version(version_id)

    if not version.data:
        raise HTTPException(status_code=404, detail="Version not found")

    # Placeholder for now
    # Later this will start a new Temporal workflow
    return {
        "message": "Restore endpoint created",
        "version": version.data,
    }