
import asyncio
import os

from temporalio.client import (
    Client,
    Schedule,
    ScheduleActionStartWorkflow,
    ScheduleSpec,
)


async def create_schedule():
    temporal_address = os.getenv(
        "TEMPORAL_ADDRESS",
        "localhost:7233"
    )

    client = await Client.connect(temporal_address)

    schedule_id = "veyron-upload-cleanup"

    try:
        await client.create_schedule(
            schedule_id,
            Schedule(
                action=ScheduleActionStartWorkflow(
                    "CleanupWorkflow",
                    id="upload-cleanup-workflow",
                    task_queue="veyron-build-queue",
                ),
                spec=ScheduleSpec(
                    cron_expressions=["0 2 * * 0"],
                ),
            ),
        )

        print(
            f"Created Temporal schedule: {schedule_id}"
        )

    except Exception as e:
        print(
            f"Failed to create cleanup schedule: {e}"
        )


if __name__ == "__main__":
    asyncio.run(create_schedule())

