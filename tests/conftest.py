"""Shared test fixtures."""

from __future__ import annotations

import os

import pytest
import respx
from hypothesis import HealthCheck, settings

from triggerdev import AsyncClient, Client

settings.register_profile("ci", max_examples=200)
settings.register_profile("dev", max_examples=10, suppress_health_check=[HealthCheck.too_slow])
settings.load_profile(os.getenv("HYPOTHESIS_PROFILE", "dev"))

respx.mock.assert_all_called = True


@pytest.fixture
def base_url() -> str:
    return "https://api.trigger.dev"


@pytest.fixture
def api_key() -> str:
    return "tr_dev_sk_test_1234"


@pytest.fixture
def client(api_key: str, base_url: str) -> Client:
    return Client(api_key=api_key, base_url=base_url)


@pytest.fixture
def async_client(api_key: str, base_url: str) -> AsyncClient:
    return AsyncClient(api_key=api_key, base_url=base_url)
