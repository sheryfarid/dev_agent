import subprocess
import config

def commit_checkpoint(message: str) -> str:
    try:
        subprocess.run(["git", "add", "."], cwd=config.WORKSPACE_DIR, check=True)
        result = subprocess.run(
            ["git", "commit", "-m", message],
            cwd=config.WORKSPACE_DIR,
            capture_output=True, text=True,
        )
        return result.stdout or result.stderr
    except subprocess.CalledProcessError as e:
        return f"Git commit failed: {e}"

def rollback_last_commit() -> str:
    result = subprocess.run(
        ["git", "reset", "--hard", "HEAD~1"],
        cwd=config.WORKSPACE_DIR,
        capture_output=True, text=True,
    )
    return result.stdout or result.stderr
