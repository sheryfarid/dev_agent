import sys
import config
from orchestrator import run_pipeline

def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py \"<feature request>\"")
        sys.exit(1)

    feature_request = sys.argv[1]

    print(f"\nFeature request: {feature_request}")
    print(f"Workspace: {config.WORKSPACE_DIR}\n")

    state = run_pipeline(feature_request)

    print("\n" + "="*60)
    print("PIPELINE SUMMARY")
    print("="*60)
    for task in state.subtasks:
        print(f"  [{task.status.upper()}] {task.description} (attempts: {task.attempts})")

    if state.escalated:
        print(f"\nEscalated: {state.escalation_reason}")
    else:
        print("\nAll subtasks completed successfully.")

if __name__ == "__main__":
    main()
