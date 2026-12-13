"""Deployment resource types."""

from __future__ import annotations

from typing import Literal

from pydantic import AwareDatetime, Field, JsonValue

from triggerdev._models import _ApiModel

DeploymentStatus = Literal[
    "PENDING",
    "INSTALLING",
    "BUILDING",
    "DEPLOYING",
    "DEPLOYED",
    "FAILED",
    "CANCELED",
    "TIMED_OUT",
]


class DeploymentWorkerTask(_ApiModel):
    """A task registered in a deployment worker."""

    id: str | None = None
    slug: str | None = None
    file_path: str | None = Field(default=None, alias="filePath")
    export_name: str | None = Field(default=None, alias="exportName")


class DeploymentWorker(_ApiModel):
    """Worker information for a deployment."""

    id: str | None = None
    version: str | None = None
    tasks: list[DeploymentWorkerTask] | None = None


class DeploymentListItem(_ApiModel):
    """A deployment as returned by the list endpoint."""

    id: str | None = None
    created_at: AwareDatetime | None = Field(default=None, alias="createdAt")
    short_code: str | None = Field(default=None, alias="shortCode")
    version: str | None = None
    runtime: str | None = None
    runtime_version: str | None = Field(default=None, alias="runtimeVersion")
    status: DeploymentStatus | None = None
    deployed_at: AwareDatetime | None = Field(default=None, alias="deployedAt")
    git: dict[str, JsonValue] | None = None
    error: dict[str, JsonValue] | None = None
    external_id: str | None = Field(default=None, alias="externalId")


class DeploymentDetailObject(_ApiModel):
    """Detailed deployment as returned by the get endpoint."""

    id: str | None = None
    status: DeploymentStatus | None = None
    content_hash: str | None = Field(default=None, alias="contentHash")
    short_code: str | None = Field(default=None, alias="shortCode")
    version: str | None = None
    image_reference: str | None = Field(default=None, alias="imageReference")
    image_platform: str | None = Field(default=None, alias="imagePlatform")
    external_id: str | None = Field(default=None, alias="externalId")
    external_build_data: dict[str, JsonValue] | None = Field(default=None, alias="externalBuildData")
    error_data: dict[str, JsonValue] | None = Field(default=None, alias="errorData")
    worker: DeploymentWorker | None = None


class LatestDeploymentObject(_ApiModel):
    """Latest deployment as returned by the get-latest endpoint."""

    id: str | None = None
    status: DeploymentStatus | None = None
    content_hash: str | None = Field(default=None, alias="contentHash")
    short_code: str | None = Field(default=None, alias="shortCode")
    version: str | None = None
    image_reference: str | None = Field(default=None, alias="imageReference")
    error_data: dict[str, JsonValue] | None = Field(default=None, alias="errorData")


class PromoteDeploymentResult(_ApiModel):
    """Result of promoting a deployment version."""

    id: str | None = None
    version: str | None = None
    short_code: str | None = Field(default=None, alias="shortCode")


class DeploymentsPagination(_ApiModel):
    """Cursor-based pagination for the list deployments endpoint."""

    next: str | None = None


class ListDeploymentsResult(_ApiModel):
    """Top-level response from GET /api/v1/deployments."""

    data: list[DeploymentListItem] | None = None
    pagination: DeploymentsPagination | None = None


__all__ = [
    "DeploymentDetailObject",
    "DeploymentListItem",
    "DeploymentStatus",
    "DeploymentWorker",
    "DeploymentWorkerTask",
    "DeploymentsPagination",
    "LatestDeploymentObject",
    "ListDeploymentsResult",
    "PromoteDeploymentResult",
]
