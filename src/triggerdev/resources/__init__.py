"""Trigger.dev API resource clients."""

from triggerdev.resources.batches import AsyncBatches, Batches
from triggerdev.resources.bulk_actions import AsyncBulkActions, BulkActions
from triggerdev.resources.concurrency_limits import AsyncConcurrencyLimits, ConcurrencyLimits
from triggerdev.resources.dashboards import AsyncDashboards, Dashboards
from triggerdev.resources.deployments import AsyncDeployments, Deployments
from triggerdev.resources.envvars import AsyncEnvvars, Envvars
from triggerdev.resources.errors import AsyncErrors, Errors
from triggerdev.resources.query import AsyncQuery, Query
from triggerdev.resources.queues import AsyncQueues, Queues
from triggerdev.resources.runs import AsyncRuns, Runs
from triggerdev.resources.schedules import AsyncSchedules, Schedules
from triggerdev.resources.sessions import AsyncSessions, Sessions
from triggerdev.resources.tasks import AsyncTasks, Tasks
from triggerdev.resources.waitpoints import AsyncWaitpoints, Waitpoints
from triggerdev.resources.webhooks import AsyncWebhooks, Webhooks

__all__ = [
    "AsyncBatches",
    "AsyncBulkActions",
    "AsyncConcurrencyLimits",
    "AsyncDashboards",
    "AsyncDeployments",
    "AsyncEnvvars",
    "AsyncErrors",
    "AsyncQuery",
    "AsyncQueues",
    "AsyncRuns",
    "AsyncSchedules",
    "AsyncSessions",
    "AsyncTasks",
    "AsyncWaitpoints",
    "AsyncWebhooks",
    "Batches",
    "BulkActions",
    "ConcurrencyLimits",
    "Dashboards",
    "Deployments",
    "Envvars",
    "Errors",
    "Query",
    "Queues",
    "Runs",
    "Schedules",
    "Sessions",
    "Tasks",
    "Waitpoints",
    "Webhooks",
]
