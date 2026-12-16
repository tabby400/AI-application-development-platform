
from datetime import timedelta

from temporalio import workflow


@workflow.defn
class CleanupWorkflow:
    """
    Scheduled Temporal workflow for removing
    expired user uploads from Backblaze B2.
    """

    @workflow.run
    async def run(self) -> int:
        from app.engine.temporal.activities.upload_cleanup_activity import (
            upload_cleanup_activity,
        )

        return await workflow.execute_activity(
            upload_cleanup_activity,
            start_to_close_timeout=timedelta(minutes=10),
        )
