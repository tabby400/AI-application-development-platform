
import logging

from app.core.config import UPLOAD_RETENTION_DAYS
from app.engine.storage.b2_client import B2Client


logger = logging.getLogger(__name__)


def cleanup_expired_uploads() -> int:
    """
    Delete user-uploaded media that has exceeded
    the configured retention period.

    Returns:
        Number of files deleted.
    """

    b2 = B2Client()

    if not b2.enabled:
        logger.info(
            "[UPLOAD CLEANUP] B2 is not enabled. Cleanup skipped."
        )
        return 0

    logger.info(
        "[UPLOAD CLEANUP] Checking for uploads older than %s days.",
        UPLOAD_RETENTION_DAYS,
    )

    expired_uploads = b2.list_user_uploads(
        older_than_days=UPLOAD_RETENTION_DAYS
    )

    deleted_count = 0

    for upload in expired_uploads:
        try:
            deleted = b2.delete_file(
                file_id=upload["file_id"],
                file_name=upload["file_name"],
            )

            if deleted:
                deleted_count += 1

        except Exception:
            logger.exception(
                "[UPLOAD CLEANUP] Failed to delete %s",
                upload.get("file_name"),
            )

    logger.info(
        "[UPLOAD CLEANUP] Completed. Deleted %s expired uploads.",
        deleted_count,
    )

    return deleted_count

