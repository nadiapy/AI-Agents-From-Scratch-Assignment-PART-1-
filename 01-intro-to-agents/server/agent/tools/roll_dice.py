import random

from pydantic import BaseModel, Field

from agent.tools.tool import Tool


class RollDiceArgs(BaseModel):
    sides: int = Field(
        ge=1,
        description="The number of sides on the die (e.g. 6 for a standard die, 20 for a d20).",
    )


def roll_dice(args: RollDiceArgs) -> str:
    return str(random.randint(1, args.sides))


roll_dice_tool = Tool(
    name="roll_dice",
    description="Roll a die with the given number of sides and return a random number from 1 to sides.",
    args=RollDiceArgs,
    execute=roll_dice,
)
