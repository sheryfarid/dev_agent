import subprocess
import shutil
import config

def run_command(command: str) -> dict:
    """
    Runs a shell command restricted to the workspace directory.
    Used by Tester to run pytest, and could be extended for linters.
    Auto-prefixes with `python -m` if the command starts with a
    module name (e.g. pytest) that isn't directly on PATH.
    """
    parts = command.split()
    if parts and shutil.which(parts[0]) is None:
        try:
            import importlib
            importlib.import_module(parts[0])
            parts = ["python", "-m"] + parts
            command = " ".join(parts)
        except ImportError:
            pass

    try:
        result = subprocess.run(
            parts,
            cwd=config.WORKSPACE_DIR,
            capture_output=True,
            text=True,
            timeout=config.SANDBOX_TIMEOUT_SECONDS,
        )
        return {
            "passed": result.returncode == 0,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode,
        }
    except subprocess.TimeoutExpired:
        return {"passed": False, "stdout": "", "stderr": "Command timed out", "returncode": -1}
    except FileNotFoundError as e:
        return {"passed": False, "stdout": "", "stderr": str(e), "returncode": -1}
