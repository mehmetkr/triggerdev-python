"""LLM-optimized tool descriptions for Trigger.dev operations."""

from __future__ import annotations

TOOL_DESCRIPTIONS: dict[str, str] = {
    "trigger_task": (
        "Trigger a single task run on Trigger.dev. "
        "Provide the task identifier and an optional JSON payload. "
        "Returns the run ID and status."
    ),
    "batch_trigger_task": (
        "Trigger multiple runs of the same task in a single request. "
        "Provide the task identifier and a list of items, "
        "each containing a payload for one run. "
        "Returns a list of run IDs."
    ),
    "list_runs": (
        "List task runs with optional filters. "
        "Filter by status (e.g. COMPLETED, EXECUTING, FAILED), "
        "task identifier, or tags. "
        "Returns a paginated list of runs with their IDs and statuses."
    ),
    "get_run": (
        "Retrieve detailed information about a specific run by its ID. "
        "Returns the run status, task identifier, timestamps, "
        "and other metadata."
    ),
    "get_run_result": (
        "Retrieve the output of a completed run by its ID. "
        "Returns the run's output data. "
        "Only works for runs that have finished successfully."
    ),
    "cancel_run": (
        "Cancel a run that is currently queued or executing. "
        "Provide the run ID to cancel. "
        "Returns confirmation of the cancellation."
    ),
    "replay_run": (
        "Replay a previously completed or failed run. "
        "Creates a new run with the same configuration as the original. "
        "Provide the original run ID."
    ),
    "list_schedules": (
        "List all configured schedules. "
        "Returns a paginated list of schedules with their cron expressions, "
        "task identifiers, and status."
    ),
    "create_schedule": (
        "Create a new cron schedule for a task. "
        "Requires the task identifier, a cron expression, "
        "and a deduplication key to prevent duplicates. "
        "Optionally set an external ID for your own tracking."
    ),
    "delete_schedule": (
        "Delete a schedule by its ID. "
        "The schedule will stop triggering new runs. "
        "Existing runs from this schedule are not affected."
    ),
}
