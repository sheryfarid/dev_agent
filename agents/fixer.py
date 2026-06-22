import llm_client
import config
from state import Subtask, PipelineState

SYSTEM_PROMPT = """You are a debugging agent. You will be given a failing test's \
error output and a description of the change that caused it. Diagnose the most \
likely root cause and produce a specific, actionable fix instruction for the \
coder agent to follow. Be precise about what is wrong — do not just restate the error.

Respond with ONLY the fix instruction, written as a direct instruction (e.g. \
"The function is missing a None check on line X, add validation before...").
"""

def diagnose(task: Subtask, test_result: dict, state: PipelineState) -> str:
    user_message = f"""Subtask: {task.description}
Attempt: {task.attempts}
Test stderr:
{test_result.get('stderr', '')[:2000]}
Test stdout:
{test_result.get('stdout', '')[:1000]}
"""
    fix_instruction = llm_client.call(
        system_prompt=SYSTEM_PROMPT,
        user_message=user_message,
        model=config.FIXER_MODEL,
    )
    state.log("fixer", f"Diagnosis for subtask {task.id}", {"fix_instruction": fix_instruction})
    return fix_instruction
