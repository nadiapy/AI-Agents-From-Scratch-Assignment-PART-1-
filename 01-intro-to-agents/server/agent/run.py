from dotenv import load_dotenv
from google import genai

from agent.prompt import SYSTEM_PROMPT
from agent.execute_tool import execute_tool
from agent.tools import TOOLS


MODEL = "gemini-3.5-flash-lite"

load_dotenv("../.env")  # puts GEMINI_API_KEY in the environment

# Reads the key from there. If the model is overloaded, try twice and then fail,
# so the page shows an error instead of waiting forever. The timeout is in ms.
client = genai.Client(
    http_options={"timeout": 30_000, "retry_options": {"attempts": 2}}
)


TOOL_DEFINITIONS = [tool.definition() for tool in TOOLS.values()]
MAX_STEPS = 10


def run_agent(user_message: str) -> str:
    history: list[dict] = [
        {"type": "user_input", "content": [{"type": "text", "text": user_message}]}
    ]

    for _ in range(MAX_STEPS):
        response = client.interactions.create(
            model=MODEL,
            system_instruction=SYSTEM_PROMPT,
            input=history,
            tools=TOOL_DEFINITIONS,
            generation_config={"max_output_tokens": 16000},
            store=False,
        )

        usage = response.usage
        print(
            f"[{response.status}, {usage.total_input_tokens} in, "
            f"{usage.total_thought_tokens} thinking, "
            f"{usage.total_output_tokens} out]",
            flush=True,
        )

        tool_calls = [
            step for step in (response.steps or []) if step.type == "function_call"
        ]
        if not tool_calls:
            return response.output_text or ""

        for step in response.steps:
            history.append(step.model_dump(exclude_none=True))

        for call in tool_calls:
            output = execute_tool(call.name, call.arguments or {})
            print(f"[tool {call.name}] -> {output}", flush=True)
            history.append(
                {
                    "type": "function_result",
                    "call_id": call.id,
                    "name": call.name,
                    "result": output,
                }
            )

    return "I ran out of steps while trying to answer that."
