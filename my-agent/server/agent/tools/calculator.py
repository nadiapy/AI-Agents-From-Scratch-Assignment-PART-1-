import ast
import operator

from pydantic import BaseModel, Field

from agent.tools.tool import Tool

ALLOWED_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def _safe_eval(node: ast.AST) -> float:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in ALLOWED_OPS:
        return ALLOWED_OPS[type(node.op)](_safe_eval(node.left), _safe_eval(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in ALLOWED_OPS:
        return ALLOWED_OPS[type(node.op)](_safe_eval(node.operand))
    raise ValueError("Unsupported expression")


class CalculatorArgs(BaseModel):
    expression: str = Field(
        description="A mathematical expression to evaluate (e.g. '(25 * 4) + 18', '100 / 8', '2 ** 10')."
    )


def calculate(args: CalculatorArgs) -> str:
    try:
        tree = ast.parse(args.expression, mode="eval")
        result = _safe_eval(tree.body)
        return str(result)
    except Exception as err:
        return f"Could not evaluate '{args.expression}': {err}"


calculator_tool = Tool(
    name="calculate",
    description="Safely evaluate a mathematical expression and return the exact numeric result.",
    args=CalculatorArgs,
    execute=calculate,
)
