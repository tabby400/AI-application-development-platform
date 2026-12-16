import os

from temporalio.client import Client


TEMPORAL_ADDRESS = os.getenv(
    "TEMPORAL_ADDRESS",
    "localhost:7233"
)


async def get_temporal_client():
    return await Client.connect(TEMPORAL_ADDRESS)
