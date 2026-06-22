from dataclasses import dataclass, field
from typing import Literal, Optional
from datetime import datetime
import json

@dataclass
class Subtask:
    id: str
    description: str
    status: Literal["pending", "in_progress", "done", "failed"] = "pending"
    files_touched: list[str] = field(default_factory=list)
    attempts: int = 0
    last_error: Optional[str] = None
    last_diff: Optional[str] = None

@dataclass
class PipelineState:
    feature_request: str
    subtasks: list[Subtask] = field(default_factory=list)
    current_subtask_idx: int = 0
    test_results: Optional[dict] = None
    history: list[dict] = field(default_factory=list)  # full reasoning trace
    iteration_count: int = 0
    escalated: bool = False
    escalation_reason: Optional[str] = None

    def current_task(self) -> Optional[Subtask]:
        if self.current_subtask_idx < len(self.subtasks):
            return self.subtasks[self.current_subtask_idx]
        return None

    def log(self, agent: str, message: str, data: dict = None):
        entry = {
            "timestamp": datetime.now().isoformat(),
            "agent": agent,
            "message": message,
            "data": data or {}
        }
        self.history.append(entry)
        print(f"[{agent.upper()}] {message}")

    def save_trace(self, path: str):
        with open(path, "w") as f:
            json.dump({
                "feature_request": self.feature_request,
                "subtasks": [vars(t) for t in self.subtasks],
                "history": self.history,
                "escalated": self.escalated,
                "escalation_reason": self.escalation_reason,
            }, f, indent=2)
