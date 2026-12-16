"""Timeout configuration: global and per-request."""

from triggerdev import Client, Timeout

# Global timeout: applies to all requests
client = Client(timeout=30.0)

# Granular timeout with separate connect/read/write/pool values
client_granular = Client(
    timeout=Timeout(connect=5.0, read=120.0, write=10.0, pool=10.0)
)

# Per-request timeout: overrides the global default for one call
run = client.runs.retrieve("run_abc123", timeout=60.0)

# Per-request granular timeout
page = client.runs.list(
    page_size=100,
    timeout=Timeout(connect=5.0, read=120.0),
)

client.close()
client_granular.close()
