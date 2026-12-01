"""Webhook resource types."""

from __future__ import annotations

from typing import Annotated, Any, Literal

from pydantic import AwareDatetime, Field

from triggerdev._models import _ApiModel

WebhookDeliveryStatus = Literal[
    "pending",
    "processing",
    "succeeded",
    "failed",
    "filtered",
    "unmatched",
]
"""Delivery routing status."""

WebhookEndpointStatus = Literal["active", "inactive", "deleting"]
"""Endpoint lifecycle status."""

WebhookSecretProvisioning = Literal["provider", "integrator", "either"]
"""Who supplies the signing secret."""

WebhookTargetType = Literal["task", "session", "waiter"]
"""Delivery target type."""

WebhookTargetStatus = Literal["pending", "succeeded", "failed", "filtered"]
"""Per-target delivery status."""

WebhookSubscriberType = Literal["task", "session"]
"""Subscriber type for endpoint detail."""

WebhookPreviousSecretTtlSeconds = Annotated[
    int,
    Field(ge=0, le=604800),
]
"""How long the replaced secret keeps verifying (0..604800 seconds)."""

WebhookWaiterErrorCode = Literal[
    "webhook_waiter_limit",
    "webhook_endpoint_not_found",
    "webhook_filter_invalid",
    "invalid_request",
]
"""Error code for webhook waiter operations."""

WebhookWaiterErrorReason = Literal[
    "environment_limit",
    "endpoint_limit",
    "shape_limit",
    "timeout_too_long",
]
"""Reason detail for webhook_waiter_limit."""


class WebhookEndpointObject(_ApiModel):
    """A webhook endpoint."""

    id: str = Field(
        ...,
        examples=["wh_cm1a2b3c4d5e6f"],
    )
    declared_id: str = Field(
        ...,
        alias="declaredId",
        examples=["stripe"],
    )
    source: str = Field(
        ...,
        examples=["stripe"],
    )
    status: WebhookEndpointStatus
    secret_provisioning: WebhookSecretProvisioning = Field(
        ...,
        alias="secretProvisioning",
    )
    secret_set: bool = Field(
        ...,
        alias="secretSet",
    )
    tenant_id: str | None = Field(
        ...,
        alias="tenantId",
    )
    external_ref: str | None = Field(
        ...,
        alias="externalRef",
    )
    url: str
    created_at: AwareDatetime = Field(
        ...,
        alias="createdAt",
    )
    updated_at: AwareDatetime = Field(
        ...,
        alias="updatedAt",
    )


class WebhookEndpointSubscriber(_ApiModel):
    """A task or agent subscribing to an endpoint."""

    id: str = Field(
        ...,
        examples=["process-checkout"],
    )
    type: WebhookSubscriberType
    task_id: str = Field(
        ...,
        alias="taskId",
    )
    filter: str | None = Field(...)


class WebhookEndpointDetailObject(WebhookEndpointObject):
    """Full endpoint detail (extends WebhookEndpointObject)."""

    subscribers: list[WebhookEndpointSubscriber]
    setup_prompt: str = Field(
        ...,
        alias="setupPrompt",
    )


class WebhookDeliveryEndpoint(_ApiModel):
    """Endpoint reference on a delivery."""

    id: str = Field(
        ...,
        examples=["wh_cm1a2b3c4d5e6f"],
    )
    declared_id: str = Field(
        ...,
        alias="declaredId",
        examples=["stripe"],
    )


class WebhookDeliveryListItem(_ApiModel):
    """A delivery in a listing."""

    id: str = Field(
        ...,
        examples=["whd_1234"],
    )
    endpoint: WebhookDeliveryEndpoint | None
    status: WebhookDeliveryStatus
    external_delivery_id: str = Field(
        ...,
        alias="externalDeliveryId",
    )
    is_test: bool = Field(
        ...,
        alias="isTest",
    )
    created_at: AwareDatetime = Field(
        ...,
        alias="createdAt",
    )
    processed_at: AwareDatetime | None = Field(
        ...,
        alias="processedAt",
    )


class WebhookDeliveryTargetWaiters(_ApiModel):
    """Waiter summary for a delivery target."""

    matched: int
    resumed: int
    failed: int


class WebhookDeliveryTarget(_ApiModel):
    """Per-subscriber or waiter delivery target."""

    id: str
    type: WebhookTargetType
    status: WebhookTargetStatus
    reason: str | None
    error: str | None
    run_id: str | None = Field(
        ...,
        alias="runId",
    )
    session_id: str | None = Field(
        ...,
        alias="sessionId",
    )
    waiters: WebhookDeliveryTargetWaiters | None


class WebhookDeliveryObject(WebhookDeliveryListItem):
    """Full delivery detail (extends WebhookDeliveryListItem)."""

    idempotency_key: str = Field(
        ...,
        alias="idempotencyKey",
    )
    event: Any
    headers: dict[str, str] | None = Field(...)
    raw_body_hash: str | None = Field(
        ...,
        alias="rawBodyHash",
    )
    error: str | None = Field(...)
    filter_reason: str | None = Field(
        ...,
        alias="filterReason",
    )
    targets: list[WebhookDeliveryTarget]
    updated_at: AwareDatetime = Field(
        ...,
        alias="updatedAt",
    )


class RotateWebhookEndpointSecretResponse(_ApiModel):
    """Response from rotating an endpoint's secret."""

    id: str
    secret_set: bool = Field(
        ...,
        alias="secretSet",
    )
    secret: str
    previous_secret_expires_at: AwareDatetime | None = Field(
        default=None,
        alias="previousSecretExpiresAt",
    )


class SetWebhookEndpointSecretResponse(_ApiModel):
    """Response from setting an endpoint's secret."""

    id: str
    secret_set: bool = Field(
        ...,
        alias="secretSet",
    )
    previous_secret_expires_at: AwareDatetime | None = Field(
        default=None,
        alias="previousSecretExpiresAt",
    )


class CreateWebhookWaiterRequest(_ApiModel):
    """Body for POST /api/v1/webhooks/{endpoint}/waiters."""

    match: dict[str, str | int | float | bool] | None = None
    filter: str | None = None
    timeout: str | None = None
    tags: str | list[str] | None = None
    idempotency_key: str | None = Field(
        default=None,
        alias="idempotencyKey",
    )
    idempotency_key_ttl: str | None = Field(
        default=None,
        alias="idempotencyKeyTTL",
    )


class CreateWebhookWaiterResponse(_ApiModel):
    """Response from creating a webhook waiter."""

    id: str = Field(
        ...,
        examples=["waitpoint_abc123"],
    )
    url: str | None = None
    expires_at: AwareDatetime = Field(
        ...,
        alias="expiresAt",
    )
    is_cached: bool = Field(
        ...,
        alias="isCached",
    )


class WebhookWaiterErrorResponse(_ApiModel):
    """Error response for webhook waiter operations."""

    error: str
    code: WebhookWaiterErrorCode
    reason: WebhookWaiterErrorReason | None = None


class CancelWebhookWaiterResponse(_ApiModel):
    """Response from cancelling a webhook waiter."""

    cancelled: bool
    reason: Literal["too_late"] | None = None
    delivery_id: str | None = Field(
        default=None,
        alias="deliveryId",
    )


class ReplayWebhookDeliveryResponse(_ApiModel):
    """Response from replaying a delivery."""

    delivery_id: str = Field(
        ...,
        alias="deliveryId",
    )
    replayed_from: str = Field(
        ...,
        alias="replayedFrom",
    )


class WebhookDeliveriesPagination(_ApiModel):
    """Page cursors for delivery listings."""

    next: str | None = None
    previous: str | None = None


class ListWebhookDeliveriesResult(_ApiModel):
    """A page of webhook deliveries."""

    data: list[WebhookDeliveryListItem]
    pagination: WebhookDeliveriesPagination


class ListWebhookEndpointsResult(_ApiModel):
    """List of webhook endpoints (no pagination)."""

    data: list[WebhookEndpointObject]


__all__ = [
    "CancelWebhookWaiterResponse",
    "CreateWebhookWaiterRequest",
    "CreateWebhookWaiterResponse",
    "ListWebhookDeliveriesResult",
    "ListWebhookEndpointsResult",
    "ReplayWebhookDeliveryResponse",
    "RotateWebhookEndpointSecretResponse",
    "SetWebhookEndpointSecretResponse",
    "WebhookDeliveriesPagination",
    "WebhookDeliveryEndpoint",
    "WebhookDeliveryListItem",
    "WebhookDeliveryObject",
    "WebhookDeliveryStatus",
    "WebhookDeliveryTarget",
    "WebhookDeliveryTargetWaiters",
    "WebhookEndpointDetailObject",
    "WebhookEndpointObject",
    "WebhookEndpointStatus",
    "WebhookEndpointSubscriber",
    "WebhookPreviousSecretTtlSeconds",
    "WebhookSecretProvisioning",
    "WebhookSubscriberType",
    "WebhookTargetStatus",
    "WebhookTargetType",
    "WebhookWaiterErrorCode",
    "WebhookWaiterErrorReason",
    "WebhookWaiterErrorResponse",
]
