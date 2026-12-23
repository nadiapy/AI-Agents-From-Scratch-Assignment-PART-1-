import random
from pydantic import BaseModel, Field
from agent.tools.tool import Tool

# Step 1: Arguments
class RollDiceArgs(BaseModel):
    sides: int = Field(
        ge=1,
        description="The number of sides on the die (e.g. 6 for a standard die, 20 for a d20).",
    )
    # Step 2: Python function
def roll_dice(args: RollDiceArgs) -> str:
    return str(random.randint(1, args.sides))


# Step 3: Tool object
roll_dice_tool = Tool(
    name="roll_dice",
    description="Roll a die with the given number of sides and return a random number from 1 to sides.",
    args=RollDiceArgs,
    execute=roll_dice,
)