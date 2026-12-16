
import asyncio
import os

import sentry_sdk
from temporalio.client import Client
from temporalio.worker import Worker

from .workflows import BuildWorkflow
from .cleanup_workflow import CleanupWorkflow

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
from app.engine.temporal.activities.analytics_activity import build_completed_analytics
from app.engine.temporal.activities.assemble_activity import assemble_activity
from app.engine.temporal.activities.upload_cleanup_activity import upload_cleanup_activity


async def run_worker():

    sentry_sdk.init(
        dsn=os.getenv("SENTRY_DSN"),
        environment=os.getenv("ENV", "development"),
        traces_sample_rate=1.0,
    )

    temporal_address = os.getenv(
        "TEMPORAL_ADDRESS",
        "localhost:7233"
    )

    client = await Client.connect(temporal_address)

    worker = Worker(
        client,

        task_queue="veyron-build-queue",

        workflows=[
            BuildWorkflow,
            CleanupWorkflow,
        ],

        activities=[

            architect_activity,

            image_activity,

            video_activity,
            composer_activity,

            generate_frontend,

            backend_activity,

            database_activity,

            security_activity,

            testing_activity,

            devops_activity,

            assemble_activity,

            build_completed_analytics,
             upload_cleanup_activity,
        ],
    )

    print("===================================")
    print(" Veyron Temporal Worker Running")
    print(" Task Queue: veyron-build-queue")
    print(" Registered Activities:")
    print("  • Architect")
    print("  • Image")
    print("  • Video")
    print("  • Composer")
    print("  • UI")
    print("  • Backend")
    print("  • Database")
    print("  • Security")
    print("  • Testing")
    print("  • DevOps")
    print("  • Assembler")
    print("  • Upload Cleanup") 
    print("===================================")

    await worker.run()


if __name__ == "__main__":
    asyncio.run(run_worker())
