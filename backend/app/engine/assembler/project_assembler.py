from typing import Dict, Any
from datetime import datetime
import copy


class ProjectAssembler:
    """
    Veyron Build Engine — Assembly Layer

    Responsibility:
    - Combine outputs from UI / Backend / Database agents
    - Include Media Pipeline outputs
    - Include Claude 3D Composer output
    - Normalize structure
    - Produce DevOps-ready artifact bundle

    DOES NOT:
    - Decide deployment paths
    - Define runtime env
    - Perform infra provisioning
    """


    def assemble(
        self,
        *,
        spec: Any,
        ui: Dict[str, Any],
        backend: Dict[str, Any],
        database: Dict[str, Any],
        build_id: str,
        media: Dict[str, Any] = None,
        composer_output: Dict[str, Any] = None,
    ) -> Dict[str, Any]:


        # -----------------------------
        # Validate spec
        # -----------------------------

        if not spec:
            raise ValueError(
                "BuildSpec is missing"
            )


        project_id = (
            spec.build_id
            if hasattr(spec, "build_id")
            else spec.get("build_id")
        )


        if not project_id:
            raise ValueError(
                "Missing build_id in spec"
            )


        # -----------------------------
        # Normalize agent outputs
        # -----------------------------

        def unwrap(
            agent_result: Dict[str, Any]
        ) -> Dict[str, Any]:
            """
            Extract usable artifact structure from agent output.

            Supports:
            - {"artifact": {...}}
            - {"files": {...}}
            - {"data": {...}}
            """

            if not isinstance(agent_result, dict):
                return {}


            return (
                agent_result.get("artifact")
                or agent_result.get("files")
                or agent_result.get("data")
                or {}
            )


        ui_artifact = unwrap(ui)

        backend_artifact = unwrap(
            backend
        )

        database_artifact = unwrap(
            database
        )



        # -----------------------------
        # Build assembled contract
        # -----------------------------

        assembled = {

            "project_id": project_id,

            "build_id": build_id,


            # -------------------------
            # BuildSpec (source of truth)
            # -------------------------

            "spec": copy.deepcopy(
                spec.model_dump()
                if hasattr(spec, "model_dump")
                else spec
            ),



            # -------------------------
            # Aggregated artifacts
            # -------------------------

            "artifacts": {

                "ui": copy.deepcopy(
                    ui_artifact
                ),

                "backend": copy.deepcopy(
                    backend_artifact
                ),

                "database": copy.deepcopy(
                    database_artifact
                ),


                # MEDIA PIPELINE
                # Contains:
                # - generated images
                # - generated videos
                # - uploaded assets

                "media": copy.deepcopy(
                    media or {}
                ),


                # CLAUDE 3D COMPOSER OUTPUT
                # Contains:
                # - scene configuration
                # - 3D composition data
                # - asset placement

                "composer": copy.deepcopy(
                    composer_output or {}
                ),

            },



            # -------------------------
            # DevOps-friendly view layer
            # -------------------------

            "devops_view": {

                "ui_files": ui_artifact.get(
                    "files",
                    []
                ),

                "backend_files": backend_artifact.get(
                    "files",
                    []
                ),

                "database_files": database_artifact.get(
                    "files",
                    []
                ),

            },



            # -------------------------
            # Pipeline metadata
            # -------------------------

            "pipeline": {

                "stage": "B-09_ASSEMBLED",

                "created_at": datetime.utcnow().isoformat(),


                "agents_used": [

                    "ui",

                    "backend",

                    "database",

                    "image",

                    "video",

                    "composer",

                ],

            },



            # -------------------------
            # Build status
            # -------------------------

            "status": "ready_for_security_scan",

        }


        return assembled



assembler = ProjectAssembler()