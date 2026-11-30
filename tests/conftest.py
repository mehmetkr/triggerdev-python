"""Shared test fixtures."""

from __future__ import annotations

import pytest

from triggerdev import Client


@pytest.fixture()
def base_url() -> str:
    return "https://api.trigger.dev"


@pytest.fixture()
def api_key() -> str:
    return "tr_dev_sk_test_1234"


@pytest.fixture()
def client(api_key: str, base_url: str) -> Client:
    return Client(api_key=api_key, base_url=base_url)
