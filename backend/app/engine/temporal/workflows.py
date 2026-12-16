from temporalio import workflow
from datetime import timedelta
import asyncio

with workflow.unsafe.imports_passed_through():

    from app.engine.temporal.activities.architect_activity import architect_activity

    from app.engine.temporal.activities.image_activity import image_activity

    from app.engine.temporal.activities.video_activity import video_activity
    from app.engine.temporal.activities.composer_activity import composer_activity

    from app.engine.temporal.activities.ui_activity import generate_frontend
    from app.engine.temporal.activities.backend_activity import backend_activity
    from app.engine.temporal.activities.database_activity import database_activity

    from app.engine.temporal.activities.security_activity import security_activity
    from app.engine.temporal.activities.testing_activity import testing_activity
    from app.engine.temporal.activities.devops_activity import devops_activity
    from app.engine.temporal.activities.assemble_activity import assemble_activity

    from app.engine.temporal.activities.analytics_activity import build_completed_analytics

    from app.engine.models.build_spec import BuildSpec


@workflow.defn
class BuildWorkflow:

    @workflow.run
    async def run(
        self,
        build_request: dict
    ) -> dict:

        workflow.logger.info(
            "BUILD START"
        )

        build_id = build_request["build_id"]

        prompt = build_request["prompt"]


        # MEDIA PIPELINE
        # Uploaded assets from Backblaze manifest

        assets = build_request.get(
            "assets",
            []
        )


        # =========================
        # STEP 1: ARCHITECT
        # =========================

        raw_spec = await workflow.execute_activity(
            architect_activity,

            {
                "build_id": build_id,

                "project_id": build_id,

                "prompt": prompt,

                "asset_manifest": assets,
            },

            start_to_close_timeout=timedelta(
                seconds=60
            ),
        )


        build_spec = BuildSpec.model_validate(
            raw_spec
        )

        spec_dict = build_spec.model_dump()



        # =========================
        # STEP 1.5: IMAGE AGENT
        # =========================
        # Generates AI images from media_plan

        image_assets = await workflow.execute_activity(
            image_activity,

            spec_dict,

            start_to_close_timeout=timedelta(
                minutes=5
            ),
        )


        spec_dict["generated_images"] = image_assets




        # =========================
        # STEP 1.6: VIDEO AGENT
        # =========================
        # Animates images marked animate=True

        asset_manifest = {

            "build_id": build_id,

            "assets": image_assets.get(
                "generated_images",
                []
            )

        }


        video_assets = await workflow.execute_activity(
            video_activity,

            asset_manifest,

            start_to_close_timeout=timedelta(
                minutes=10
            ),
        )


        spec_dict["generated_videos"] = video_assets

        # =========================
        # STEP 1.7: CLAUDE COMPOSER
        # =========================
        # Builds the cinematic Three.js scene
        # using the BuildSpec and media assets.

        composer_output = await workflow.execute_activity(
            composer_activity,

            {
                "build_spec": spec_dict,

                "asset_manifest": {

                    "build_id": build_id,

                    "images": image_assets,

                    "videos": video_assets,

                    "uploads": assets,
                },
            },

            start_to_close_timeout=timedelta(
                minutes=10
            ),
        )

        spec_dict["composer_output"] = composer_output

        # =========================
        # STEP 2: PARALLEL AGENTS
        # =========================

        ui_task = workflow.execute_activity(
            generate_frontend,

            {
                **spec_dict,
                "composer_output": composer_output,
            },

            start_to_close_timeout=timedelta(
                minutes=10
            ),
        )


        backend_task = workflow.execute_activity(
            backend_activity,

            spec_dict,

            start_to_close_timeout=timedelta(
                minutes=10
            ),
        )


        database_task = workflow.execute_activity(
            database_activity,

            spec_dict,

            start_to_close_timeout=timedelta(
                minutes=10
            ),
        )


        ui, backend, database = await asyncio.gather(
            ui_task,
            backend_task,
            database_task,
        )




        # =========================
        # STEP 3: ASSEMBLER
        # =========================

        assembled_project = await workflow.execute_activity(
            assemble_activity,

            {
                "build_id": build_id,

                "spec": spec_dict,

                "ui": ui,

                "backend": backend,

                "database": database,

                "media": {

                    "images": image_assets,

                    "videos": video_assets,
                    "composer": composer_output,

                },

            },

            start_to_close_timeout=timedelta(
                minutes=5
            ),
        )




        # =========================
        # STEP 4: SECURITY
        # =========================

        security_result = await workflow.execute_activity(
            security_activity,

            {
                "build_id": build_id,

                "assembled": assembled_project,
            },

            start_to_close_timeout=timedelta(
                minutes=3
            ),
        )


        if security_result.get(
            "status"
        ) == "fail":

            return {

                "status": "security_failed",

                "security": security_result,

            }




        # =========================
        # STEP 5: TESTING
        # =========================

        testing_result = await workflow.execute_activity(
            testing_activity,

            spec_dict,

            start_to_close_timeout=timedelta(
                minutes=5
            ),
        )





        # =========================
        # STEP 6: DEVOPS
        # =========================

        devops_result = await workflow.execute_activity(
            devops_activity,

            {
                "build_id": build_id,

                "spec": spec_dict,

                "assembled": assembled_project,

            },

            start_to_close_timeout=timedelta(
                minutes=15
            ),
        )


        deployment = devops_result.get(
            "artifact",
            {}
        )




        # =========================
        # STEP 7: ANALYTICS
        # =========================

        await workflow.execute_activity(
            build_completed_analytics,

            {
                "build_id": build_id,

                "deployment": deployment,

                "security": security_result,

                "testing": testing_result,

            },

            start_to_close_timeout=timedelta(
                seconds=30
            ),
        )




        return {

            "status": "completed",

            "build_id": build_id,

            "project": assembled_project,

            "security": security_result,

            "testing": testing_result,

            "deployment": {

                "status": deployment.get(
                    "status"
                ),

                "url": deployment.get(
                    "url"
                ),

            },

        }