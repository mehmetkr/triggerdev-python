"""Async client usage with asyncio."""

import asyncio

from triggerdev import AsyncClient


async def main() -> None:
    async with AsyncClient() as client:
        # Trigger a task
        result = await client.tasks.trigger(
            "process-upload", payload={"file_id": "abc123"}
        )
        print(f"Run ID: {result.id}")

        # List runs with filtering
        page = await client.runs.list(status=["COMPLETED"], page_size=10)
        async for run in page:
            print(f"  {run.id}: {run.status}")


asyncio.run(main())
