from pydantic import ValidationError

from agent.tools import TOOLS


# The model asked for a tool. We look it up, check its arguments and run it.
# Whatever happens, the model gets text back, so it can tell the user.
def execute_tool(name: str, args: dict) -> str:
    tool = TOOLS.get(name)
    if tool is None:
        return f"Unknown tool: {name}"

        # A tool that fails must not crash the agent. We tell the model what went
    # wrong instead, so it can try something else or explain it to the user.
    try:
        return str(tool.execute(checked_args))
    except Exception as error:
        return f"Error running {name}: {error}"
