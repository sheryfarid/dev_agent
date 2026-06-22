import os
import difflib
import config

def _safe_path(relative_path: str) -> str:
    """Prevent path traversal outside the workspace directory."""
    full_path = os.path.abspath(os.path.join(config.WORKSPACE_DIR, relative_path))
    workspace_abs = os.path.abspath(config.WORKSPACE_DIR)
    if not full_path.startswith(workspace_abs):
        raise ValueError(f"Path {relative_path} escapes workspace directory")
    return full_path

def list_files(directory: str = ".") -> list[str]:
    target = _safe_path(directory)
    results = []
    for root, dirs, files in os.walk(target):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "node_modules", ".venv")]
        for f in files:
            rel = os.path.relpath(os.path.join(root, f), config.WORKSPACE_DIR)
            results.append(rel)
    return results

def read_file(path: str) -> str:
    full_path = _safe_path(path)
    if not os.path.exists(full_path):
        return f"ERROR: file not found: {path}"
    with open(full_path, "r", encoding="utf-8") as f:
        return f.read()

def write_file(path: str, content: str) -> str:
    full_path = _safe_path(path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)

    old_content = ""
    if os.path.exists(full_path):
        with open(full_path, "r", encoding="utf-8") as f:
            old_content = f.read()

    diff = "".join(difflib.unified_diff(
        old_content.splitlines(keepends=True),
        content.splitlines(keepends=True),
        fromfile=f"a/{path}",
        tofile=f"b/{path}",
    ))

    if config.REQUIRE_CONFIRMATION:
        print(f"\n--- Proposed change to {path} ---")
        print(diff or "(new file)")
        confirm = input("Apply this change? [y/N]: ").strip().lower()
        if confirm != "y":
            return f"REJECTED: user declined change to {path}"

    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content)

    return f"OK: wrote {path}\n{diff}"


# OpenAI tool schemas for the Coder agent
FILESYSTEM_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List all files in the workspace codebase, optionally scoped to a subdirectory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {"type": "string", "description": "Subdirectory to list, default '.' for root"}
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read the full contents of a file in the workspace.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Relative path to the file"}
                },
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write or overwrite a file in the workspace with new content. Shows a diff before applying.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Relative path to the file"},
                    "content": {"type": "string", "description": "Full new content of the file"},
                },
                "required": ["path", "content"],
            },
        },
    },
]

def execute_tool(name: str, args: dict):
    if name == "list_files":
        return list_files(args.get("directory", "."))
    elif name == "read_file":
        return read_file(args["path"])
    elif name == "write_file":
        return write_file(args["path"], args["content"])
    return f"ERROR: unknown tool {name}"
