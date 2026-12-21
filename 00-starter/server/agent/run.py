def ask_model(steps: list[dict]):
    response = client.interactions.create(
        model=MODEL,
        system_instruction=SYSTEM_PROMPT,
        input=steps,
        tools=[tool.definition() for tool in TOOLS.values()],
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
    return response


def run_agent(user_message: str) -> str:
    steps = [{"type": "user_input", "content": [{"type": "text", "text": user_message}]}]
    response = ask_model(steps)
    calls = [step for step in response.steps if step.type == "function_call"]
    if not calls:
        return response.output_text or ""

    steps += [step.model_dump(mode="json", exclude_none=True) for step in response.steps]

    for call in calls:
        result = execute_tool(call.name, call.arguments)
        print(f"  tool {call.name}({call.arguments}) -> {result}", flush=True)
        steps.append(
            {"type": "function_result", "call_id": call.id, "name": call.name, "result": result}
        )

    response = ask_model(steps)
    return response.output_text or "I needed more than one round of tools to answer that."
