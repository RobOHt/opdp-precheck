"""One-off start up work for a deployment: apply database migrations and check the bucket.

Run as ``python -m service.app.bootstrap`` before the API and workers start: the compose
``bootstrap`` service locally, a one-off task in the deploy pipeline in AWS. It waits for
Postgres and object storage to answer, so it can start alongside them.
"""

from __future__ import annotations

import logging
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy.exc import OperationalError
from tenacity import Retrying, before_sleep_log, retry_if_exception_type, stop_after_delay, wait_exponential

from service.app.errors import TransientError
from service.app.observability import configure_logging
from service.app.settings import Settings, get_settings
from service.app.storage import ObjectStore

logger = logging.getLogger("precheck.bootstrap")

ALEMBIC_INI = Path(__file__).resolve().parents[1] / "alembic.ini"


def _until_reachable(exception: type[Exception]) -> Retrying:
    return Retrying(
        retry=retry_if_exception_type(exception),
        wait=wait_exponential(multiplier=0.5, max=5),
        stop=stop_after_delay(90),
        before_sleep=before_sleep_log(logger, logging.WARNING),
        reraise=True,
    )


def migrate() -> None:
    """Upgrade the database (PRECHECK_DATABASE_URL) to the latest migration."""
    config = Config(str(ALEMBIC_INI))
    config.attributes["configure_logging"] = False
    for attempt in _until_reachable(OperationalError):
        with attempt:
            command.upgrade(config, "head")


def prepare_bucket(settings: Settings) -> None:
    """Create the bucket when allowed (local MinIO), otherwise only check that it is reachable."""
    store = ObjectStore.from_settings(settings)
    for attempt in _until_reachable(TransientError):
        with attempt:
            if settings.s3_create_bucket:
                created = store.ensure_bucket()
                logger.info("bucket %s %s", settings.s3_bucket, "created" if created else "already exists")
            else:
                store.ping()


def main() -> None:
    settings = get_settings()
    configure_logging(settings.log_level, settings.log_format)
    migrate()
    logger.info("database migrated to head")
    prepare_bucket(settings)
    logger.info("bootstrap finished")


if __name__ == "__main__":
    main()
