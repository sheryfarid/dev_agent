from openai import OpenAI
import config
import json

client = OpenAI(api_key=config.OPENAI_API_KEY)

def call(system_prompt: str, user_message: str, model: str, json_mode: bool = False) -> str:
    """Simple single-shot call, no tools. Used by Planner, Tester, Fixer."""
    kwargs = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
    }
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}

    response = client.chat.completions.create(**kwargs)
    return response.choices[0].message.content


def call_with_tools(system_prompt: str, user_message: str, tools: list, tool_executor, model: str, max_turns: int = 8) -> str:
    """
    Agent loop with tool calling. Used by the Coder agent to read files,
    list directories, and write files. Loops until the model stops
    requesting tools or max_turns is hit.
    """
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message},
    ]

    for turn in range(max_turns):
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=tools,
        )
        msg = response.choices[0].message
        messages.append(msg.model_dump(exclude_none=True))

        if not msg.tool_calls:
            return msg.content or ""

        for tool_call in msg.tool_calls:
            func_name = tool_call.function.name
            func_args = json.loads(tool_call.function.arguments)
            result = tool_executor(func_name, func_args)
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result),
            })

    return "Max turns reached without final response."
