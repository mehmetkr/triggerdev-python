# ADR-005: AI Agent Tool Integration

**Status:** Accepted
**Date:** 2026-12-10

## Context

AI agent frameworks (LangChain, LangGraph, OpenAI Assistants, Anthropic tool_use) need structured tool definitions to let LLMs call external APIs. The SDK already has 54 typed operations across 9 resources, backed by 94 Pydantic models. Exposing these as agent-ready tools is a differentiator: no first-party Python tool integration exists for Trigger.dev (confirmed by competitor scan, 2026-12-10).

The adapter-based approach to tool integration (wrapping SDK methods as agent tools) is a well-established pattern used by Stripe (`stripe-agent-toolkit`), Composio, and LangChain Community tools. The differentiation is not the architecture but being the first-party Trigger.dev integration with LLM-optimized schemas and curated tool descriptions.

The design must solve four problems:

1. **Schema generation**: Produce clean JSON Schema that LLMs consume well, without `$ref`, `$defs`, or opaque `anyOf` patterns that confuse models.
2. **Parameter dispatch**: Route flat tool parameters to the correct SDK method, splitting path parameters, query parameters, and body fields correctly per operation.
3. **Framework adapters**: Provide ready-to-use tools for LangChain/LangGraph while keeping the core format-agnostic so OpenAI and Anthropic formats work with no extra dependency.
4. **Client binding**: Tools need a configured `Client` or `AsyncClient` to make API calls, but the tool definition layer should not own authentication.

Four architectural approaches were evaluated.

## Alternatives

### 1. Separate companion package (`triggerdev-agent-toolkit`)

A standalone PyPI package wrapping the core SDK, following Stripe's `stripe-agent-toolkit` pattern.

| Factor | Assessment |
|---|---|
| Install friction | Higher: users install two packages |
| Release coupling | Independent releases, but must track core SDK versions |
| Dependency isolation | LangChain stays out of the core package |
| Discoverability | Lower: users must know the companion exists |
| Maintenance | Separate CI, separate tests, separate changelog |

**Rejected.** Stripe's scale (hundreds of endpoints, multiple language SDKs, dedicated team) justifies a companion package. At our scale (54 operations, single maintainer), the overhead inverts the benefit. The SDK's existing optional-dependency pattern handles isolation without a second package.

### 2. Monolithic tools module with framework-specific code

A single `triggerdev.tools` module that imports LangChain at module level and provides `BaseTool` subclasses directly.

| Factor | Assessment |
|---|---|
| Simplicity | High for LangChain users |
| Framework lock-in | Fatal: forces LangChain as a runtime dependency or fails on import |
| OpenAI/Anthropic support | Requires separate code paths or wrappers |
| Type safety | Depends on LangChain's typing, which is less strict than ours |

**Rejected.** Making LangChain a hard dependency contradicts the SDK's zero-unnecessary-dependency principle. Users on OpenAI Assistants or raw Anthropic API would pull in LangChain for nothing.

### 3. MCP server (Model Context Protocol)

Expose SDK operations as an MCP server. MCP is inherently framework-agnostic, supports tool discovery, and is natively supported by Claude, Cursor, and other agent hosts. Stripe recently migrated from in-package tools to a hosted MCP server at `mcp.stripe.com`.

| Factor | Assessment |
|---|---|
| Framework coverage | Native in Claude, Cursor; LangChain has MCP adapter; OpenAI Agents SDK has MCP support |
| Dependency isolation | MCP server is a separate process; zero impact on the SDK |
| Distribution | Requires hosting (for hosted MCP) or a local server process |
| Developer experience | More complex setup than `get_tools(client)` |
| Ecosystem maturity | MCP is early-stage; spec is evolving |

**Deferred, not rejected.** MCP is the likely long-term direction, but the developer experience cost (running a server process vs. calling a function) makes it premature as the primary interface. The layered architecture (Alternative 4) accommodates an MCP adapter alongside in-process adapters. MCP is designed as a future phase once the tool registry and descriptions stabilize.

### 4. Layered architecture: framework-agnostic core + optional adapters

A `triggerdev.tools` subpackage with:
- A core module defining tool metadata (name, description, parameter schema) using only Pydantic and stdlib
- Dedicated tool parameter models (not `_ApiModel` subclasses) with LLM-friendly schemas
- An executor with explicit dispatch functions per tool (no dynamic `getattr` chains)
- Adapter modules for each framework that import the framework only when the adapter is used

| Factor | Assessment |
|---|---|
| Zero new runtime deps | Core uses only Pydantic (already a dependency) |
| Framework support | LangChain, OpenAI, Anthropic via thin adapters; MCP via future adapter |
| Type safety | Dedicated Pydantic models with clean JSON Schema output |
| Discoverability | Same package, same docs, same `pip install triggerdev` |
| Maintenance | One CI, one changelog, adapters are ~30 lines each |

## Decision

**Use approach 4: layered architecture with framework-agnostic core and optional adapters.**

### Evidence

The JSON Schema format is the universal substrate. All three major providers consume it:

| Provider | Tool definition format | Schema field |
|---|---|---|
| OpenAI | `{"type": "function", "function": {"name", "description", "parameters"}}` | `parameters` (JSON Schema) |
| Anthropic | `{"name", "description", "input_schema"}` | `input_schema` (JSON Schema) |
| LangChain | `BaseTool` with `args_schema` (Pydantic model) | Pydantic model (generates JSON Schema) |

The existing SDK Pydantic models (`_ApiModel` subclasses) produce JSON Schema via `model_json_schema()`, but their output is unsuitable for LLM consumption: camelCase property names from aliases, `$defs`/`$ref` for nested types, and opaque `{"anyOf": [{}, {"type": "null"}]}` for nullable fields. Tool parameter models are therefore a separate, purpose-built layer.

### Module layout

```
src/triggerdev/
    tools/
        __init__.py          # Public API: get_tools(), get_openai_tools(), ToolDefinition
        _core.py             # ToolDefinition dataclass, tool registry
        _executor.py         # Binds tool definitions to a Client, dispatches calls
        _params.py           # Tool parameter models (plain BaseModel, no aliases)
        _descriptions.py     # LLM-optimized tool descriptions
        _schema.py           # Schema post-processing (inline $defs, simplify anyOf)
        langchain.py         # LangChain adapter (lazy import)
        openai.py            # OpenAI adapter (no external deps)
        anthropic.py         # Anthropic adapter (no external deps)
```

### Core design

#### ToolDefinition

A framework-agnostic tool descriptor. No external dependencies beyond Pydantic.

```python
@dataclass(frozen=True)
class ToolDefinition:
    name: str                          # e.g. "trigger_task", matches ^[a-zA-Z0-9_-]{1,64}$
    description: str                   # LLM-optimized, not the API docstring
    parameters_schema: type[BaseModel] # Dedicated tool param model (not _ApiModel)
    is_read_only: bool                 # Safe for agents with restricted permissions
    _execute: Callable                 # Dispatch function (not part of public API)
```

Tool names must match `^[a-zA-Z0-9_-]{1,64}$` (OpenAI's constraint, the strictest across providers; Anthropic allows up to 128 characters). All curated tool names use `snake_case` and are well under 64 characters.

#### Toolkit factory

Tools are bound to a client instance at construction time. The factory returns framework-specific tool objects.

```python
from triggerdev import Client
from triggerdev.tools import get_tools, get_openai_tools

client = Client(api_key="...")

# LangChain / LangGraph
tools = get_tools(client)  # list[StructuredTool]

# OpenAI function calling
tools = get_openai_tools(client)  # list[dict]

# Anthropic tool_use
tools = get_anthropic_tools(client)  # list[dict]

# Framework-agnostic (for custom integrations)
from triggerdev.tools import get_tool_definitions
definitions = get_tool_definitions()  # list[ToolDefinition]
```

#### Curated tool set

Not all 54 operations are agent-useful. The initial set targets operations accessible through the main `Client` resource tree that an AI agent most commonly needs. Each tool specifies exactly which parameters are exposed to the LLM.

| Tool name | SDK method | Exposed params | Rationale |
|---|---|---|---|
| `trigger_task` | `client.tasks.trigger()` | `task_id`, `payload` | Core action: start a background job |
| `batch_trigger_task` | `client.tasks.batch_trigger()` | `task_id`, `items` | Trigger multiple runs of one task |
| `list_runs` | `client.runs.list()` | `status`, `task_identifier`, `tag`, `page_size` | Find runs (4 of 14 params exposed) |
| `get_run` | `client.runs.retrieve()` | `run_id` | Check run details and status |
| `get_run_result` | `client.runs.result()` | `run_id` | Get completed run output |
| `cancel_run` | `client.runs.cancel()` | `run_id` | Stop a running task |
| `replay_run` | `client.runs.replay()` | `run_id` | Re-execute a failed run (0 of 16 override params exposed) |
| `list_schedules` | `client.schedules.list()` | `per_page` | View recurring jobs |
| `create_schedule` | `client.schedules.create()` | `task`, `cron`, `deduplication_key`, `external_id` | Set up recurring execution |
| `delete_schedule` | `client.schedules.delete()` | `schedule_id` | Remove a recurring job |

This covers 10 operations. Session I/O (`ChannelClient.send()` / `ChannelClient.read()`) exists in `_channels.py` but is not wired through the main `Client` resource tree. Session tools are deferred until the channel client is integrated into the client's accessor pattern.

The tool registry is extensible: users can add custom tool definitions for any SDK method.

**Parameter curation rationale:** Operations with many parameters (e.g., `list_runs` has 14, `replay_run` has 17) expose only the parameters an LLM can meaningfully control. Pagination cursors, date range filters, and low-level override options are omitted because they produce poor LLM decisions. Users needing full parameter access use the SDK directly.

#### Tool parameter models

Tool parameter models are **separate from** the SDK's `_ApiModel` types. This is a deliberate choice:

| Concern | SDK models (`_ApiModel`) | Tool param models |
|---|---|---|
| Property names | camelCase aliases (`taskIdentifier`) | snake_case (`task_identifier`) |
| Nested types | `$defs`/`$ref` in JSON Schema | Flattened, no `$ref` |
| Nullable fields | `{"anyOf": [{type}, {"type": "null"}]}` | Omitted or simple `Optional` |
| Field descriptions | API-oriented | LLM-oriented (action, purpose, example) |
| Base class | `_ApiModel(BaseModel)` with `populate_by_name` | Plain `BaseModel` |

Each tool gets a dedicated model in `_params.py`:

```python
class TriggerTaskParams(BaseModel):
    """Parameters for triggering a Trigger.dev task."""
    task_id: str = Field(description="The task identifier to trigger")
    payload: dict[str, object] = Field(
        default_factory=dict,
        description="JSON payload to pass to the task (e.g. {'url': 'https://...'})",
    )
```

The `payload` field uses `dict[str, object]` rather than `dict[str, Any]` to avoid Pydantic generating an empty JSON Schema. The schema override for `payload` is set explicitly:

```python
payload: dict[str, object] = Field(
    default_factory=dict,
    description="JSON payload to pass to the task",
    json_schema_extra={"type": "object", "additionalProperties": True},
)
```

**Maintenance burden:** 10 tool parameter models must be kept in sync with the SDK types when operations change. This is acceptable at our scale (10 models, single maintainer, infrequent API changes). Each model is 5-10 lines. The test suite verifies that tool param field names map to valid SDK method parameters.

#### Schema post-processing

The `_schema.py` module post-processes `model_json_schema()` output to ensure LLM compatibility:

1. **Inline `$defs`**: Replace all `$ref` references with their definitions inline
2. **Simplify nullable**: Convert `{"anyOf": [{"type": "string"}, {"type": "null"}]}` to `{"type": "string"}` with the field marked optional
3. **Strip metadata**: Remove `title` fields that add noise without value
4. **Validate OpenAI strict mode**: Ensure the schema is compatible with OpenAI's structured output constraints (no unsupported keywords)

This post-processing runs once per tool at registration time and the result is cached on the `ToolDefinition`.

#### Executor dispatch

The `_executor.py` module binds `ToolDefinition` instances to a `Client`. Each tool has an explicit dispatch function that maps flat tool parameters to the correct SDK method call, handling the path/query/body parameter split.

```python
def _make_executors(client: Client) -> dict[str, Callable]:
    return {
        "trigger_task": lambda params: client.tasks.trigger(
            params["task_id"],
            payload=params.get("payload"),
        ),
        "list_runs": lambda params: client.runs.list(
            status=params.get("status"),
            task_identifier=params.get("task_identifier"),
            tag=params.get("tag"),
            page_size=params.get("page_size"),
        ),
        "get_run": lambda params: client.runs.retrieve(params["run_id"]),
        "get_run_result": lambda params: client.runs.result(params["run_id"]),
        "cancel_run": lambda params: client.runs.cancel(params["run_id"]),
        "replay_run": lambda params: client.runs.replay(params["run_id"]),
        "list_schedules": lambda params: client.schedules.list(
            per_page=params.get("per_page"),
        ),
        "create_schedule": lambda params: client.schedules.create(
            task=params["task"],
            cron=params["cron"],
            deduplication_key=params["deduplication_key"],
            external_id=params.get("external_id"),
        ),
        "delete_schedule": lambda params: client.schedules.delete(
            params["schedule_id"],
        ),
        "batch_trigger_task": lambda params: client.tasks.batch_trigger(
            params["task_id"],
            items=params["items"],
        ),
    }
```

This explicit dispatch eliminates dynamic `getattr` chains and makes the path/query/body parameter routing visible and testable. Each lambda is a one-liner that directly calls the SDK method with the correct argument mapping.

For async, a parallel `_make_async_executors(async_client: AsyncClient)` returns equivalent `async def` closures (Python does not support `async lambda`):

```python
def _make_async_executors(client: AsyncClient) -> dict[str, Callable]:
    async def _trigger_task(params: dict) -> object:
        return await client.tasks.trigger(
            params["task_id"], payload=params.get("payload"),
        )
    async def _get_run(params: dict) -> object:
        return await client.runs.retrieve(params["run_id"])
    # ... one async def per tool
    return {"trigger_task": _trigger_task, "get_run": _get_run, ...}
```

#### Response serialization

Tool return values are serialized to strings for LLM consumption. Raw SDK responses (Pydantic models, pagination objects) are too verbose and structured for effective LLM processing.

| Return type | Serialization |
|---|---|
| Single Pydantic model | `model.model_dump_json(indent=2)` truncated to 4KB |
| Paginated list | First 5 items as JSON array, with `"... and N more items"` suffix |
| Simple value (str, bool) | `str(value)` |
| `None` | `"Success"` |

The 4KB truncation and 5-item limit prevent LLM context window waste. Users needing full responses use the SDK directly.

```python
def _serialize_response(result: object) -> str:
    if isinstance(result, _ApiModel):
        text = result.model_dump_json(indent=2)
        if len(text) > 4096:
            return text[:4096] + "\n... (truncated, use SDK directly for full response)"
        return text
    if hasattr(result, "data") and isinstance(result.data, list):
        items = result.data[:5]
        text = json.dumps([item.model_dump() for item in items], indent=2, default=str)
        remaining = len(result.data) - 5
        if remaining > 0:
            text += f"\n... and {remaining} more items"
        return text
    if result is None:
        return "Success"
    return str(result)
```

### Adapter design

Each adapter is a thin module that converts `ToolDefinition` into the framework's format. Adapter modules import their framework dependency **inside their public functions** (lazy import), not at module top level. This ensures `from triggerdev.tools import langchain` does not trigger the import until a function is called.

```python
# langchain.py - lazy import pattern
def to_langchain_tools(
    definitions: list[ToolDefinition],
    executor: ToolExecutor,
) -> list:
    try:
        from langchain_core.tools import StructuredTool
    except ImportError:
        raise ImportError(
            "triggerdev.tools.langchain requires langchain-core. "
            "Install it with: pip install triggerdev[langchain]"
        ) from None

    tools = []
    for defn in definitions:
        tool = StructuredTool.from_function(
            func=executor.make_sync_callable(defn),
            coroutine=executor.make_async_callable(defn),
            name=defn.name,
            description=defn.description,
            args_schema=defn.parameters_schema,
            handle_tool_error=True,
        )
        tools.append(tool)
    return tools
```

The `coroutine` parameter wires native async execution via `AsyncClient`, so LangGraph async agents get true async calls instead of thread-pool fallback.

**OpenAI adapter** (~15 lines, no external deps):
```python
def to_openai_tool(defn: ToolDefinition, schema: dict) -> dict:
    return {
        "type": "function",
        "function": {
            "name": defn.name,
            "description": defn.description,
            "parameters": schema,
        },
    }
```

**Anthropic adapter** (~15 lines, no external deps):
```python
def to_anthropic_tool(defn: ToolDefinition, schema: dict) -> dict:
    return {
        "name": defn.name,
        "description": defn.description,
        "input_schema": schema,
    }
```

The `schema` argument is the post-processed JSON Schema from `_schema.py`, not raw `model_json_schema()` output.

### Optional dependencies

LangChain is an optional dependency. The core module and OpenAI/Anthropic adapters require nothing beyond Pydantic.

```toml
[project.optional-dependencies]
langchain = ["langchain-core>=0.3.0,<0.4"]
```

The version range is capped at `<0.4` because LangChain has a history of breaking changes across minor versions. The CI test matrix includes min (`0.3.0`) and max (latest `0.3.x`) versions.

### Async support

The `ToolExecutor` holds both a sync `Client` and an optional `AsyncClient`. The factory accepts either or both:

```python
# Sync only
tools = get_tools(client)

# Sync + async (for LangGraph async agents)
tools = get_tools(client, async_client=async_client)
```

When `async_client` is provided, the LangChain adapter wires both `func` (sync) and `coroutine` (async) on each `StructuredTool`. Without it, async falls back to LangChain's default thread-pool execution.

For OpenAI and Anthropic, users handle execution themselves. The executor provides both `call(tool_name, params)` and `acall(tool_name, params)`.

### Error handling

The executor owns error handling. When a tool call raises an `APIError`, the executor catches it and returns a structured error string. The error includes the status code and message but not internal details (request IDs, stack traces).

```python
def _execute_tool(self, name: str, params: dict) -> str:
    try:
        result = self._executors[name](params)
        return _serialize_response(result)
    except APIError as e:
        return f"Error: {e.status_code} {e.message}"
    except TriggerDevError as e:
        return f"Error: {e}"
```

LangChain's `handle_tool_error=True` is set as a secondary safety net, but the executor's catch runs first. The two do not conflict because the executor returns a string (not an exception), so LangChain's error handler never triggers on API errors.

### Future: MCP

MCP is the likely long-term direction for agent tool distribution. The design accommodates this:

- `ToolDefinition` maps 1:1 to MCP tool definitions (name, description, inputSchema)
- The curated tool registry and LLM-optimized descriptions are shared across all adapters including a future MCP server
- A `triggerdev.tools.mcp` module can expose tools as an MCP server without changing the core layer

MCP implementation is a future phase. The in-process adapter approach ships first because: (a) simpler developer experience (function call vs. server process), (b) broader framework compatibility today, (c) the tool registry design validates before MCP adds distribution complexity.

### Test strategy

| Layer | Test approach |
|---|---|
| Parameter models | Verify `model_json_schema()` output has no `$ref`, `$defs`, or opaque `anyOf` patterns |
| Schema post-processing | Property-based tests: any `_ApiModel` schema fed through post-processing produces LLM-clean output |
| Executor dispatch | For each tool: mock HTTP layer, call executor, verify correct SDK method called with correct argument mapping |
| Response serialization | Verify truncation, pagination summarization, and None handling |
| LangChain adapter | Optional test suite (skipped when `langchain-core` not installed); verify `StructuredTool` creation, sync and async invocation, error handling |
| OpenAI/Anthropic adapters | Snapshot tests: verify dict output matches provider format specs exactly |
| Param sync | For each tool: verify that every field in the tool param model maps to a valid parameter on the corresponding SDK method |
| Integration | End-to-end test: mock LangChain agent selects and executes a tool against mock client |

The LangChain test matrix runs against `langchain-core` 0.3.0 (min) and latest 0.3.x (max) in CI.

### Security considerations

- Tools never store or expose the API key. The `Client` instance manages authentication.
- `is_read_only` flag enables agents with restricted permissions (read-only tools only).
- Tool descriptions do not leak internal API details, endpoint paths, or authentication mechanisms.
- Response serialization strips internal metadata before returning to the LLM.
