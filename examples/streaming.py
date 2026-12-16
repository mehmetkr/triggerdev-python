"""SSE streaming with automatic reconnection."""

import httpx2

from triggerdev import ChannelClient

# ChannelClient wraps session channel .in/.out endpoints
channel = ChannelClient(
    http_client=httpx2.Client(),
    base_url="https://api.trigger.dev",
    api_key="tr_dev_sk_...",
)

session_id = "sess_abc123"

# Send a message to the session's input channel
result = channel.send(session_id, {"command": "start"})
print(f"Sent: ok={result['ok']}, seq={result['seq']}")

# Read events with automatic reconnection on transient failures
# Reconnects with exponential backoff and Last-Event-ID resume
with channel.read_with_reconnect(session_id, max_reconnects=5) as stream:
    for event in stream:
        print(f"Event: {event.event} | Data: {event.data}")
        if event.event == "complete":
            break
