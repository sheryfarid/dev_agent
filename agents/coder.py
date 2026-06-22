import llm_client
import config
from tools.filesystem import FILESYSTEM_TOOLS, execute_tool
from state import Subtask, PipelineState

SYSTEM_PROMPT = """You are a senior software engineer agent working inside an \
existing codebase. You will be given a specific subtask to implement.

ALWAYS start by using list_files and read_file to understand the existing code \
before writing anything. Never guess at file contents. Make the smallest \
reasonable change that accomplishes the subtask — do not refactor unrelated code.

When you are confident in your change, use write_file to apply it. You may \
write to multiple files if the subtask requires it. When finished, respond \
with a brief summary of what you changed and why.
"""

def implement(task: Subtask, state: PipelineState, fix_instruction: str = None) -> str:
    user_message = f"Subtask: {task.description}"
    if fix_instruction:
        user_message += f"\n\nPrevious attempt failed. Fix instruction from diagnosis:\n{fix_instruction}"

    summary = llm_client.call_with_tools(
        system_prompt=SYSTEM_PROMPT,
        user_message=user_message,
        tools=FILESYSTEM_TOOLS,
        tool_executor=execute_tool,
        model=config.CODER_MODEL,
    )
    state.log("coder", f"Implemented subtask {task.id}", {"summary": summary})
    return summary
