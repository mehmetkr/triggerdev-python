"""AI agent tool definitions with framework adapters."""

from triggerdev import Client
from triggerdev.tools import create_tool_executor, get_tool_definitions

# Get all available tool definitions
tools = get_tool_definitions()
for tool in tools:
    print(f"  {tool.name}: {tool.description}")

# Create an executor bound to a live client
client = Client()
executor = create_tool_executor(client)

# Execute a tool by name (as an LLM agent would)
result = executor["list_runs"](status="COMPLETED", limit="5")
print(result)

# OpenAI function calling format
from triggerdev.tools.openai import to_openai_tools

openai_tools = to_openai_tools()
# Pass to openai.chat.completions.create(tools=openai_tools, ...)

# Anthropic tool use format
from triggerdev.tools.anthropic import to_anthropic_tools

anthropic_tools = to_anthropic_tools()
# Pass to anthropic.messages.create(tools=anthropic_tools, ...)

client.close()
