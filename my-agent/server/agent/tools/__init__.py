from agent.tools.calculator import calculator_tool
from agent.tools.currency import currency_tool
from agent.tools.notes import notes_tool
from agent.tools.tool import Tool

# All the tools the agent can use, by name.
TOOLS: dict[str, Tool] = {
    tool.name: tool for tool in [calculator_tool, currency_tool, notes_tool]
}
