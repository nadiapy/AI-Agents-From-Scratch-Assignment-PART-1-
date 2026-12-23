# All the tools the agent can use, by name.
from agent.tools.date_time import date_time_tool
from agent.tools.roll_dice import roll_dice_tool
from agent.tools.tool import Tool
from agent.tools.weather import weather_tool

# All the tools the agent can use, by name.
TOOLS: dict[str, Tool] = {
    tool.name: tool for tool in [date_time_tool, roll_dice_tool, weather_tool]
}