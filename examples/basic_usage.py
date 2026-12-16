"""Basic sync client usage."""

from triggerdev import Client

with Client() as client:
    # Trigger a task with a payload
    result = client.tasks.trigger("send-welcome-email", payload={"user_id": 42})
    print(f"Run ID: {result.id}")

    # Retrieve the run to check its status
    run = client.runs.retrieve(result.id)
    print(f"Status: {run.status}")

    # List recent runs
    page = client.runs.list(page_size=5)
    for run in page:
        print(f"  {run.id}: {run.status}")
