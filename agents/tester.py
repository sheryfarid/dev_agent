import llm_client
import config
from tools.sandbox import run_command
from state import Subtask, PipelineState

SYSTEM_PROMPT = """You are a testing agent. Given a description of a code change, \
suggest the exact pytest command that should be run to validate it. If no tests \
exist yet for this subtask, respond with a suggestion to write one, but default \
to suggesting: python -m pytest -x -q

Respond with ONLY the shell command, nothing else.
"""

def run_tests(task: Subtask, state: PipelineState) -> dict:
    command = llm_client.call(
        system_prompt=SYSTEM_PROMPT,
        user_message=task.description,
        model=config.TESTER_MODEL,
    ).strip()

    state.log("tester", f"Running: {command}")
    result = run_command(command)
    state.log("tester", "Test result", {"passed": result["passed"], "stderr": result["stderr"][:500]})
    return result
