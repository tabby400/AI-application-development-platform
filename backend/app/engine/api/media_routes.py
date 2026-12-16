from fastapi import APIRouter, UploadFile, File, Form, HTTPException

import tempfile
import os

from app.engine.storage.upload_service import UploadService
from app.engine.storage.asset_manifest_service import AssetManifestService


router = APIRouter(
    prefix="/media",
    tags=["Media Upload"]
)


upload_service = UploadService()
manifest_service = AssetManifestService()



@router.post(
    "/upload",
    summary="Upload build media",
    description="Uploads user images and videos to Backblaze B2 and creates asset metadata."
)
async def upload_media(
    build_id: str = Form(...),
    file: UploadFile = File(...)
):

    temp_path = None


    try:

        content = await file.read()


        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=os.path.splitext(file.filename)[1]
        ) as temp:

            temp.write(content)
            temp_path = temp.name



        # =========================
        # UPLOAD TO B2
        # =========================

        asset = upload_service.upload(
            build_id=build_id,
            file_path=temp_path,
            file_name=file.filename,
            file_size=len(content)
        )



        # =========================
        # ADD TO ASSET MANIFEST
        # =========================

        manifest_service.add_asset(
            build_id=build_id,
            filename=asset["filename"],
            b2_url=asset["b2_url"],
            asset_type=asset["type"],
            size=asset["size"],
            dimensions=None
        )



        # =========================
        # GENERATE BUILD MANIFEST
        # =========================

        manifest = manifest_service.generate_manifest(
            build_id
        )



        return {
            "success": True,
            "asset": asset,
            "asset_manifest": manifest.model_dump()
        }



    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )



    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Upload failed: {str(e)}"
        )



    finally:

        if temp_path and os.path.exists(temp_path):

            os.remove(temp_path)