"""Environment variables resource client."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Literal

if TYPE_CHECKING:
    import builtins

    import httpx2

from triggerdev._base_client import RAW, AsyncAPIResource, SyncAPIResource
from triggerdev._url import quote
from triggerdev.types.envvars import EnvVar, EnvVarValue, SucceedResponse

Environment = Literal["dev", "staging", "prod"]


class Envvars(SyncAPIResource):
    """Methods for managing environment variables."""

    def list(
        self,
        project_ref: str,
        env: Environment,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> builtins.list[EnvVar]:
        """List all environment variables for a project and environment.

        Args:
            project_ref: The project reference (starts with proj_).
            env: The environment (dev, staging, or prod).
            timeout: Override the client-level timeout for this request.

        Returns:
            A list of environment variables.
        """
        data: Any = self._request(
            "GET",
            f"/api/v1/projects/{quote(project_ref)}/envvars/{quote(env)}",
            cast_to=RAW,
            timeout=timeout,
        )
        return [EnvVar.model_validate(item) for item in data]

    def create(
        self,
        project_ref: str,
        env: Environment,
        *,
        name: str,
        value: str,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SucceedResponse:
        """Create an environment variable.

        Args:
            project_ref: The project reference (starts with proj_).
            env: The environment (dev, staging, or prod).
            name: The variable name.
            value: The variable value.
            timeout: Override the client-level timeout for this request.

        Returns:
            A success response.
        """
        return self._request(
            "POST",
            f"/api/v1/projects/{quote(project_ref)}/envvars/{quote(env)}",
            cast_to=SucceedResponse,
            body={"name": name, "value": value},
            timeout=timeout,
        )

    def upload(
        self,
        project_ref: str,
        env: Environment,
        *,
        variables: builtins.list[EnvVar],
        override: bool | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SucceedResponse:
        """Upload multiple environment variables.

        Args:
            project_ref: The project reference (starts with proj_).
            env: The environment (dev, staging, or prod).
            variables: The variables to upload.
            override: Whether to override existing variables (default false).
            timeout: Override the client-level timeout for this request.

        Returns:
            A success response.
        """
        body: dict[str, Any] = {
            "variables": [v.model_dump(by_alias=True) for v in variables],
        }
        if override is not None:
            body["override"] = override
        return self._request(
            "POST",
            f"/api/v1/projects/{quote(project_ref)}/envvars/{quote(env)}/import",
            cast_to=SucceedResponse,
            body=body,
            timeout=timeout,
        )

    def retrieve(
        self,
        project_ref: str,
        env: Environment,
        name: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> EnvVarValue:
        """Retrieve an environment variable's value.

        Args:
            project_ref: The project reference (starts with proj_).
            env: The environment (dev, staging, or prod).
            name: The variable name.
            timeout: Override the client-level timeout for this request.

        Returns:
            The variable's value.
        """
        return self._request(
            "GET",
            f"/api/v1/projects/{quote(project_ref)}/envvars/{quote(env)}/{quote(name)}",
            cast_to=EnvVarValue,
            timeout=timeout,
        )

    def delete(
        self,
        project_ref: str,
        env: Environment,
        name: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SucceedResponse:
        """Delete an environment variable.

        Args:
            project_ref: The project reference (starts with proj_).
            env: The environment (dev, staging, or prod).
            name: The variable name.
            timeout: Override the client-level timeout for this request.

        Returns:
            A success response.
        """
        return self._request(
            "DELETE",
            f"/api/v1/projects/{quote(project_ref)}/envvars/{quote(env)}/{quote(name)}",
            cast_to=SucceedResponse,
            timeout=timeout,
        )

    def update(
        self,
        project_ref: str,
        env: Environment,
        name: str,
        *,
        value: str,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SucceedResponse:
        """Update an environment variable's value.

        Args:
            project_ref: The project reference (starts with proj_).
            env: The environment (dev, staging, or prod).
            name: The variable name.
            value: The new value.
            timeout: Override the client-level timeout for this request.

        Returns:
            A success response.
        """
        return self._request(
            "PUT",
            f"/api/v1/projects/{quote(project_ref)}/envvars/{quote(env)}/{quote(name)}",
            cast_to=SucceedResponse,
            body={"value": value},
            timeout=timeout,
        )


class AsyncEnvvars(AsyncAPIResource):
    """Async methods for managing environment variables."""

    async def list(
        self,
        project_ref: str,
        env: Environment,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> builtins.list[EnvVar]:
        """List all environment variables for a project and environment.

        Args:
            project_ref: The project reference (starts with proj_).
            env: The environment (dev, staging, or prod).
            timeout: Override the client-level timeout for this request.

        Returns:
            A list of environment variables.
        """
        data: Any = await self._request(
            "GET",
            f"/api/v1/projects/{quote(project_ref)}/envvars/{quote(env)}",
            cast_to=RAW,
            timeout=timeout,
        )
        return [EnvVar.model_validate(item) for item in data]

    async def create(
        self,
        project_ref: str,
        env: Environment,
        *,
        name: str,
        value: str,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SucceedResponse:
        """Create an environment variable.

        Args:
            project_ref: The project reference (starts with proj_).
            env: The environment (dev, staging, or prod).
            name: The variable name.
            value: The variable value.
            timeout: Override the client-level timeout for this request.

        Returns:
            A success response.
        """
        return await self._request(
            "POST",
            f"/api/v1/projects/{quote(project_ref)}/envvars/{quote(env)}",
            cast_to=SucceedResponse,
            body={"name": name, "value": value},
            timeout=timeout,
        )

    async def upload(
        self,
        project_ref: str,
        env: Environment,
        *,
        variables: builtins.list[EnvVar],
        override: bool | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SucceedResponse:
        """Upload multiple environment variables.

        Args:
            project_ref: The project reference (starts with proj_).
            env: The environment (dev, staging, or prod).
            variables: The variables to upload.
            override: Whether to override existing variables (default false).
            timeout: Override the client-level timeout for this request.

        Returns:
            A success response.
        """
        body: dict[str, Any] = {
            "variables": [v.model_dump(by_alias=True) for v in variables],
        }
        if override is not None:
            body["override"] = override
        return await self._request(
            "POST",
            f"/api/v1/projects/{quote(project_ref)}/envvars/{quote(env)}/import",
            cast_to=SucceedResponse,
            body=body,
            timeout=timeout,
        )

    async def retrieve(
        self,
        project_ref: str,
        env: Environment,
        name: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> EnvVarValue:
        """Retrieve an environment variable's value.

        Args:
            project_ref: The project reference (starts with proj_).
            env: The environment (dev, staging, or prod).
            name: The variable name.
            timeout: Override the client-level timeout for this request.

        Returns:
            The variable's value.
        """
        return await self._request(
            "GET",
            f"/api/v1/projects/{quote(project_ref)}/envvars/{quote(env)}/{quote(name)}",
            cast_to=EnvVarValue,
            timeout=timeout,
        )

    async def delete(
        self,
        project_ref: str,
        env: Environment,
        name: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SucceedResponse:
        """Delete an environment variable.

        Args:
            project_ref: The project reference (starts with proj_).
            env: The environment (dev, staging, or prod).
            name: The variable name.
            timeout: Override the client-level timeout for this request.

        Returns:
            A success response.
        """
        return await self._request(
            "DELETE",
            f"/api/v1/projects/{quote(project_ref)}/envvars/{quote(env)}/{quote(name)}",
            cast_to=SucceedResponse,
            timeout=timeout,
        )

    async def update(
        self,
        project_ref: str,
        env: Environment,
        name: str,
        *,
        value: str,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SucceedResponse:
        """Update an environment variable's value.

        Args:
            project_ref: The project reference (starts with proj_).
            env: The environment (dev, staging, or prod).
            name: The variable name.
            value: The new value.
            timeout: Override the client-level timeout for this request.

        Returns:
            A success response.
        """
        return await self._request(
            "PUT",
            f"/api/v1/projects/{quote(project_ref)}/envvars/{quote(env)}/{quote(name)}",
            cast_to=SucceedResponse,
            body={"value": value},
            timeout=timeout,
        )
