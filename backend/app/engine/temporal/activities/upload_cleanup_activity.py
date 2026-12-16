from temporalio import activity


@activity.defn
async def upload_cleanup_activity() -> int:
    """
    Temporal activity that removes user uploads
    older than UPLOAD_RETENTION_DAYS.
    """

    from app.engine.jobs.upload_cleanup import cleanup_expired_uploads

    return cleanup_expired_uploads()
