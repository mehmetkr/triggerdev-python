"""Tests for deployment Pydantic models.

Verifies JSON roundtrip, alias resolution, required vs optional,
nullable handling, nested worker/task objects, status enum,
cursor-based pagination, and public API exports.
"""

from __future__ import annotations

from triggerdev.types.deployments import (
    DeploymentDetailObject,
    DeploymentListItem,
    DeploymentsPagination,
    DeploymentStatus,
    DeploymentWorker,
    DeploymentWorkerTask,
    LatestDeploymentObject,
    ListDeploymentsResult,
    PromoteDeploymentResult,
)


class TestDeploymentStatus:
    def test_literal_values(self) -> None:
        assert "PENDING" in DeploymentStatus.__args__
        assert "INSTALLING" in DeploymentStatus.__args__
        assert "BUILDING" in DeploymentStatus.__args__
        assert "DEPLOYING" in DeploymentStatus.__args__
        assert "DEPLOYED" in DeploymentStatus.__args__
        assert "FAILED" in DeploymentStatus.__args__
        assert "CANCELED" in DeploymentStatus.__args__
        assert "TIMED_OUT" in DeploymentStatus.__args__
        assert len(DeploymentStatus.__args__) == 8


class TestDeploymentWorkerTask:
    def test_full_roundtrip(self) -> None:
        data = {
            "id": "task_001",
            "slug": "my-task",
            "filePath": "src/trigger/tasks.ts",
            "exportName": "myTask",
        }
        obj = DeploymentWorkerTask.model_validate(data)
        assert obj.id == "task_001"
        assert obj.slug == "my-task"
        assert obj.file_path == "src/trigger/tasks.ts"
        assert obj.export_name == "myTask"
        dumped = obj.model_dump(by_alias=True)
        assert "filePath" in dumped
        assert "exportName" in dumped

    def test_all_optional(self) -> None:
        obj = DeploymentWorkerTask.model_validate({})
        assert obj.id is None
        assert obj.slug is None
        assert obj.file_path is None
        assert obj.export_name is None

    def test_alias_deserialization(self) -> None:
        obj = DeploymentWorkerTask.model_validate({"filePath": "index.ts"})
        assert obj.file_path == "index.ts"

    def test_snake_case_accepted(self) -> None:
        obj = DeploymentWorkerTask(file_path="index.ts", export_name="run")
        assert obj.file_path == "index.ts"
        assert obj.export_name == "run"


class TestDeploymentWorker:
    def test_full_roundtrip(self) -> None:
        data = {
            "id": "worker_001",
            "version": "20250228.1",
            "tasks": [
                {
                    "id": "task_001",
                    "slug": "my-task",
                    "filePath": "src/tasks.ts",
                    "exportName": "myTask",
                },
            ],
        }
        obj = DeploymentWorker.model_validate(data)
        assert obj.id == "worker_001"
        assert obj.version == "20250228.1"
        assert obj.tasks is not None
        assert len(obj.tasks) == 1
        assert obj.tasks[0].slug == "my-task"
        assert obj.tasks[0].file_path == "src/tasks.ts"

    def test_all_optional(self) -> None:
        obj = DeploymentWorker.model_validate({})
        assert obj.id is None
        assert obj.version is None
        assert obj.tasks is None

    def test_empty_tasks_list(self) -> None:
        obj = DeploymentWorker.model_validate({"tasks": []})
        assert obj.tasks == []

    def test_multiple_tasks(self) -> None:
        data = {
            "tasks": [
                {"id": "t1", "slug": "task-a"},
                {"id": "t2", "slug": "task-b"},
            ],
        }
        obj = DeploymentWorker.model_validate(data)
        assert obj.tasks is not None
        assert len(obj.tasks) == 2
        assert obj.tasks[1].slug == "task-b"


class TestDeploymentListItem:
    def test_full_roundtrip(self) -> None:
        data = {
            "id": "dep_001",
            "createdAt": "2026-02-28T10:00:00Z",
            "shortCode": "abc123",
            "version": "20250228.1",
            "runtime": "node",
            "runtimeVersion": "20.11.0",
            "status": "DEPLOYED",
            "deployedAt": "2026-02-28T10:05:00Z",
            "git": {"branch": "main", "commit": "abc123"},
            "error": None,
            "externalId": "ext_001",
        }
        obj = DeploymentListItem.model_validate(data)
        assert obj.id == "dep_001"
        assert obj.created_at is not None
        assert obj.short_code == "abc123"
        assert obj.version == "20250228.1"
        assert obj.runtime == "node"
        assert obj.runtime_version == "20.11.0"
        assert obj.status == "DEPLOYED"
        assert obj.deployed_at is not None
        assert obj.git == {"branch": "main", "commit": "abc123"}
        assert obj.error is None
        assert obj.external_id == "ext_001"

    def test_all_optional(self) -> None:
        obj = DeploymentListItem.model_validate({})
        assert obj.id is None
        assert obj.created_at is None
        assert obj.short_code is None
        assert obj.version is None
        assert obj.runtime is None
        assert obj.runtime_version is None
        assert obj.status is None
        assert obj.deployed_at is None
        assert obj.git is None
        assert obj.error is None
        assert obj.external_id is None

    def test_alias_roundtrip(self) -> None:
        obj = DeploymentListItem.model_validate({"createdAt": "2026-01-01T00:00:00Z", "shortCode": "xyz"})
        dumped = obj.model_dump(by_alias=True)
        assert "createdAt" in dumped
        assert "shortCode" in dumped
        assert "runtimeVersion" in dumped
        assert "deployedAt" in dumped
        assert "externalId" in dumped

    def test_nullable_fields(self) -> None:
        data = {
            "runtime": None,
            "runtimeVersion": None,
            "deployedAt": None,
            "git": None,
            "error": None,
        }
        obj = DeploymentListItem.model_validate(data)
        assert obj.runtime is None
        assert obj.runtime_version is None
        assert obj.deployed_at is None
        assert obj.git is None
        assert obj.error is None

    def test_status_values(self) -> None:
        for status in ["PENDING", "BUILDING", "DEPLOYING", "DEPLOYED", "FAILED", "CANCELED", "TIMED_OUT"]:
            obj = DeploymentListItem.model_validate({"status": status})
            assert obj.status == status

    def test_git_untyped_object(self) -> None:
        data = {"git": {"branch": "main", "commit": "abc", "nested": {"key": 1}}}
        obj = DeploymentListItem.model_validate(data)
        assert obj.git is not None
        assert obj.git["branch"] == "main"
        assert obj.git["nested"] == {"key": 1}


class TestDeploymentDetailObject:
    def test_full_roundtrip(self) -> None:
        data = {
            "id": "dep_001",
            "status": "DEPLOYED",
            "contentHash": "sha256_abc",
            "shortCode": "abc123",
            "version": "20250228.1",
            "imageReference": "registry/image:tag",
            "imagePlatform": "linux/amd64",
            "externalId": "ext_001",
            "externalBuildData": {"buildId": "build_123"},
            "errorData": None,
            "worker": {
                "id": "worker_001",
                "version": "20250228.1",
                "tasks": [{"id": "t1", "slug": "my-task", "filePath": "src/tasks.ts", "exportName": "run"}],
            },
        }
        obj = DeploymentDetailObject.model_validate(data)
        assert obj.id == "dep_001"
        assert obj.status == "DEPLOYED"
        assert obj.content_hash == "sha256_abc"
        assert obj.short_code == "abc123"
        assert obj.version == "20250228.1"
        assert obj.image_reference == "registry/image:tag"
        assert obj.image_platform == "linux/amd64"
        assert obj.external_id == "ext_001"
        assert obj.external_build_data == {"buildId": "build_123"}
        assert obj.error_data is None
        assert obj.worker is not None
        assert obj.worker.id == "worker_001"
        assert obj.worker.tasks is not None
        assert len(obj.worker.tasks) == 1
        assert obj.worker.tasks[0].file_path == "src/tasks.ts"

    def test_all_optional(self) -> None:
        obj = DeploymentDetailObject.model_validate({})
        assert obj.id is None
        assert obj.status is None
        assert obj.content_hash is None
        assert obj.short_code is None
        assert obj.version is None
        assert obj.image_reference is None
        assert obj.image_platform is None
        assert obj.external_id is None
        assert obj.external_build_data is None
        assert obj.error_data is None
        assert obj.worker is None

    def test_alias_roundtrip(self) -> None:
        obj = DeploymentDetailObject.model_validate({"contentHash": "h", "shortCode": "s", "imagePlatform": "p"})
        dumped = obj.model_dump(by_alias=True)
        assert "contentHash" in dumped
        assert "shortCode" in dumped
        assert "imageReference" in dumped
        assert "imagePlatform" in dumped
        assert "externalId" in dumped
        assert "externalBuildData" in dumped
        assert "errorData" in dumped

    def test_status_installing(self) -> None:
        obj = DeploymentDetailObject.model_validate({"status": "INSTALLING"})
        assert obj.status == "INSTALLING"

    def test_nullable_fields(self) -> None:
        data = {
            "imageReference": None,
            "externalBuildData": None,
            "errorData": None,
            "worker": None,
        }
        obj = DeploymentDetailObject.model_validate(data)
        assert obj.image_reference is None
        assert obj.external_build_data is None
        assert obj.error_data is None
        assert obj.worker is None

    def test_worker_with_tasks(self) -> None:
        data = {
            "worker": {
                "id": "w1",
                "tasks": [
                    {"id": "t1", "slug": "task-a", "filePath": "a.ts", "exportName": "taskA"},
                    {"id": "t2", "slug": "task-b", "filePath": "b.ts", "exportName": "taskB"},
                ],
            },
        }
        obj = DeploymentDetailObject.model_validate(data)
        assert obj.worker is not None
        assert obj.worker.tasks is not None
        assert len(obj.worker.tasks) == 2
        assert obj.worker.tasks[0].export_name == "taskA"
        assert obj.worker.tasks[1].file_path == "b.ts"


class TestLatestDeploymentObject:
    def test_full_roundtrip(self) -> None:
        data = {
            "id": "dep_latest",
            "status": "DEPLOYED",
            "contentHash": "sha_latest",
            "shortCode": "lat123",
            "version": "20250301.1",
            "imageReference": "registry/latest:v1",
            "errorData": None,
        }
        obj = LatestDeploymentObject.model_validate(data)
        assert obj.id == "dep_latest"
        assert obj.status == "DEPLOYED"
        assert obj.content_hash == "sha_latest"
        assert obj.short_code == "lat123"
        assert obj.version == "20250301.1"
        assert obj.image_reference == "registry/latest:v1"
        assert obj.error_data is None

    def test_all_optional(self) -> None:
        obj = LatestDeploymentObject.model_validate({})
        assert obj.id is None
        assert obj.status is None
        assert obj.content_hash is None
        assert obj.short_code is None
        assert obj.version is None
        assert obj.image_reference is None
        assert obj.error_data is None

    def test_alias_roundtrip(self) -> None:
        obj = LatestDeploymentObject.model_validate({"contentHash": "h"})
        dumped = obj.model_dump(by_alias=True)
        assert "contentHash" in dumped
        assert "shortCode" in dumped
        assert "imageReference" in dumped
        assert "errorData" in dumped

    def test_error_data_present(self) -> None:
        data = {"errorData": {"message": "build failed", "code": 1}}
        obj = LatestDeploymentObject.model_validate(data)
        assert obj.error_data is not None
        assert obj.error_data["message"] == "build failed"


class TestPromoteDeploymentResult:
    def test_full_roundtrip(self) -> None:
        data = {
            "id": "dep_promoted",
            "version": "20250228.1",
            "shortCode": "prm123",
        }
        obj = PromoteDeploymentResult.model_validate(data)
        assert obj.id == "dep_promoted"
        assert obj.version == "20250228.1"
        assert obj.short_code == "prm123"

    def test_all_optional(self) -> None:
        obj = PromoteDeploymentResult.model_validate({})
        assert obj.id is None
        assert obj.version is None
        assert obj.short_code is None

    def test_alias_roundtrip(self) -> None:
        obj = PromoteDeploymentResult.model_validate({"shortCode": "s"})
        dumped = obj.model_dump(by_alias=True)
        assert "shortCode" in dumped


class TestDeploymentsPagination:
    def test_with_next(self) -> None:
        obj = DeploymentsPagination.model_validate({"next": "cursor_abc"})
        assert obj.next == "cursor_abc"

    def test_empty(self) -> None:
        obj = DeploymentsPagination.model_validate({})
        assert obj.next is None

    def test_next_null(self) -> None:
        obj = DeploymentsPagination.model_validate({"next": None})
        assert obj.next is None


class TestListDeploymentsResult:
    def test_full_roundtrip(self) -> None:
        data = {
            "data": [
                {"id": "dep_1", "status": "DEPLOYED", "version": "20250228.1"},
                {"id": "dep_2", "status": "FAILED", "version": "20250227.1"},
            ],
            "pagination": {"next": "cursor_xyz"},
        }
        obj = ListDeploymentsResult.model_validate(data)
        assert obj.data is not None
        assert len(obj.data) == 2
        assert obj.data[0].id == "dep_1"
        assert obj.data[0].status == "DEPLOYED"
        assert obj.data[1].status == "FAILED"
        assert obj.pagination is not None
        assert obj.pagination.next == "cursor_xyz"

    def test_all_optional(self) -> None:
        obj = ListDeploymentsResult.model_validate({})
        assert obj.data is None
        assert obj.pagination is None

    def test_empty_data(self) -> None:
        obj = ListDeploymentsResult.model_validate({"data": []})
        assert obj.data == []

    def test_no_pagination(self) -> None:
        obj = ListDeploymentsResult.model_validate({"data": [{"id": "dep_1"}], "pagination": {}})
        assert obj.pagination is not None
        assert obj.pagination.next is None


class TestPublicApi:
    def test_all_exports(self) -> None:
        import triggerdev.types.deployments as mod

        expected = {
            "DeploymentDetailObject",
            "DeploymentListItem",
            "DeploymentStatus",
            "DeploymentWorker",
            "DeploymentWorkerTask",
            "DeploymentsPagination",
            "LatestDeploymentObject",
            "ListDeploymentsResult",
            "PromoteDeploymentResult",
        }
        assert set(mod.__all__) == expected
        assert len(mod.__all__) == 9

    def test_all_sorted(self) -> None:
        import triggerdev.types.deployments as mod

        assert mod.__all__ == sorted(mod.__all__)
