import json
import llm_client
import config
from state import Subtask

SYSTEM_PROMPT = """You are a software planning agent. Given a feature request and \
a plain-English description of an existing codebase, break the request into \
2-6 concrete, ordered, independently testable subtasks.

Each subtask should be small enough to implement and test in isolation. \
Order them by dependency (earlier subtasks should not depend on later ones).

Respond ONLY with valid JSON in this exact format, no other text:
{"subtasks": [{"id": "1", "description": "..."}, {"id": "2", "description": "..."}]}
"""

def plan(feature_request: str) -> list[Subtask]:
    response = llm_client.call(
        system_prompt=SYSTEM_PROMPT,
        user_message=feature_request,
        model=config.PLANNER_MODEL,
        json_mode=True,
    )
    data = json.loads(response)
    return [Subtask(id=s["id"], description=s["description"]) for s in data["subtasks"]]
