import os
from datetime import datetime
import config
from state import PipelineState
from agents import planner, coder, tester, fixer
from tools.git_tools import commit_checkpoint

def escalate_to_human(state: PipelineState, reason: str):
    state.escalated = True
    state.escalation_reason = reason
    state.log("orchestrator", f"ESCALATING TO HUMAN: {reason}")
    print(f"\n{'='*60}")
    print(f"PIPELINE STOPPED — human review needed")
    print(f"Reason: {reason}")
    print(f"{'='*60}\n")

def run_pipeline(feature_request: str) -> PipelineState:
    state = PipelineState(feature_request=feature_request)

    state.log("orchestrator", "Starting pipeline")
    state.subtasks = planner.plan(feature_request)
    state.log("planner", f"Created {len(state.subtasks)} subtasks",
               {"subtasks": [t.description for t in state.subtasks]})

    fix_instruction = None

    while state.current_subtask_idx < len(state.subtasks):
        state.iteration_count += 1

        if state.iteration_count > config.GLOBAL_MAX_ITERATIONS:
            escalate_to_human(state, "Global iteration limit reached")
            break

        task = state.current_task()
        task.status = "in_progress"

        # CODE step
        coder.implement(task, state, fix_instruction=fix_instruction)
        fix_instruction = None  # clear after use

        # TEST step
        test_result = tester.run_tests(task, state)
        state.test_results = test_result

        if test_result["passed"]:
            task.status = "done"
            commit_checkpoint(f"Completed subtask {task.id}: {task.description}")
            state.log("orchestrator", f"Subtask {task.id} passed, checkpoint committed")
            state.current_subtask_idx += 1
        else:
            task.attempts += 1
            task.last_error = test_result["stderr"]

            if task.attempts >= config.MAX_RETRIES_PER_SUBTASK:
                task.status = "failed"
                escalate_to_human(
                    state,
                    f"Subtask {task.id} failed after {task.attempts} attempts: {task.description}"
                )
                break

            # FIX step
            fix_instruction = fixer.diagnose(task, test_result, state)
            state.log("orchestrator", f"Retrying subtask {task.id} (attempt {task.attempts + 1})")

    os.makedirs(config.LOGS_DIR, exist_ok=True)
    trace_path = os.path.join(config.LOGS_DIR, f"run_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    state.save_trace(trace_path)
    state.log("orchestrator", f"Trace saved to {trace_path}")

    return state
