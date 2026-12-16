"""Error handling and retry configuration."""

from triggerdev import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    Client,
    NotFoundError,
    RateLimitError,
)

# Configure retries and timeout
client = Client(
    max_retries=3,
    timeout=30.0,
)

try:
    run = client.runs.retrieve("run_nonexistent")
except NotFoundError:
    print("Run not found")
except AuthenticationError:
    print("Invalid API key")
except RateLimitError as exc:
    print(f"Rate limited, retry after: {exc.response.headers.get('retry-after')}")
except APITimeoutError:
    print("Request timed out")
except APIConnectionError:
    print("Could not connect to Trigger.dev API")
except APIStatusError as exc:
    print(f"API error {exc.status_code}: {exc.message}")

# Disable retries for time-sensitive operations
client_no_retry = Client(max_retries=0)

client.close()
client_no_retry.close()
