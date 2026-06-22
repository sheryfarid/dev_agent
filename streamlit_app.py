"""
Streamlit UI for the dev-agent multi-agent pipeline.

Drop this file into the root of your dev-agent/ project (next to main.py).
Run with: streamlit run streamlit_app.py

This wraps your existing Planner -> Coder -> Tester -> Fixer pipeline in a
browser UI. It reuses orchestrator.run_pipeline() exactly as main.py does --
no changes needed to your agents, tools, or orchestrator.
"""

import os
import sys
import io
import json
import contextlib
from datetime import datetime

import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config

st.set_page_config(
    page_title="Dev Agent — Multi-Agent Coding Pipeline",
    page_icon="🤖",
    layout="wide",
)

# ----------------------------------------------------------------------------
# Session state setup
# ----------------------------------------------------------------------------
if "run_history" not in st.session_state:
    st.session_state.run_history = []
if "pending_confirmation" not in st.session_state:
    st.session_state.pending_confirmation = None
if "auto_approve" not in st.session_state:
    st.session_state.auto_approve = True  # default ON for the web demo


# ----------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------
def get_workspace_files():
    """List files currently in the workspace (excluding noise dirs)."""
    files = []
    workspace = config.WORKSPACE_DIR
    if not os.path.isdir(workspace):
        return files
    for root, dirs, filenames in os.walk(workspace):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", ".pytest_cache")]
        for f in filenames:
            rel = os.path.relpath(os.path.join(root, f), workspace)
            files.append(rel)
    return sorted(files)


def read_workspace_file(rel_path: str) -> str:
    full_path = os.path.join(config.WORKSPACE_DIR, rel_path)
    try:
        with open(full_path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"(could not read file: {e})"


def run_pipeline_streaming(feature_request: str, log_placeholder):
    """
    Runs the real orchestrator, capturing stdout live so the Streamlit UI
    can show agent activity as it happens (Planner/Coder/Tester/Fixer logs).
    """
    from orchestrator import run_pipeline

    log_lines = []

    class StreamlitWriter(io.StringIO):
        def write(self, s):
            if s.strip():
                log_lines.append(s)
                log_placeholder.code("".join(log_lines), language="text")
            return super().write(s)

    writer = StreamlitWriter()
    with contextlib.redirect_stdout(writer):
        state = run_pipeline(feature_request)

    return state, "".join(log_lines)


# ----------------------------------------------------------------------------
# Sidebar — configuration and safety controls
# ----------------------------------------------------------------------------
with st.sidebar:
    st.title("🤖 Dev Agent")
    st.caption("Multi-agent coding pipeline: Planner → Coder → Tester → Fixer")

    st.divider()

    st.subheader("Settings")

    api_key_set = bool(config.OPENAI_API_KEY)
    if api_key_set:
        st.success("OpenAI API key loaded from .env")
    else:
        st.error("No OpenAI API key found. Add one to your .env file and restart.")

    st.session_state.auto_approve = st.toggle(
        "Auto-approve file changes",
        value=st.session_state.auto_approve,
        help=(
            "ON: the agent applies changes automatically (recommended for this web demo, "
            "since there's no interactive terminal prompt here).\n\n"
            "OFF: behaves like config.REQUIRE_CONFIRMATION=True — "
            "not supported in this UI yet, changes will be skipped."
        ),
    )
    config.REQUIRE_CONFIRMATION = not st.session_state.auto_approve

    st.caption(f"Planner / Coder / Fixer model: `{config.PLANNER_MODEL}`")
    st.caption(f"Tester model: `{config.TESTER_MODEL}`")
    st.caption(f"Max retries per subtask: {config.MAX_RETRIES_PER_SUBTASK}")
    st.caption(f"Workspace: `{config.WORKSPACE_DIR}`")

    st.divider()

    st.subheader("Sample workspace")
    files = get_workspace_files()
    if files:
        selected_file = st.selectbox("View a file", files)
        if selected_file:
            st.code(read_workspace_file(selected_file), language="python", line_numbers=True)
    else:
        st.warning("Workspace folder is empty or missing.")


# ----------------------------------------------------------------------------
# Main panel
# ----------------------------------------------------------------------------
st.title("Multi-Agent Dev Pipeline")
st.caption(
    "Describe a feature or bug fix in plain English. The pipeline plans it, "
    "implements it in the sample workspace, tests it, and self-corrects on failure."
)

example_requests = [
    "— choose an example or write your own —",
    "Add a /version endpoint that returns {\"version\": \"1.0.0\"}",
    "Add a /multiply endpoint that takes 'a' and 'b' query params and returns their product",
    "Fix the /divide endpoint so it returns a 400 error instead of crashing on bad input",
]
example_choice = st.selectbox("Quick examples", example_requests)

default_text = "" if example_choice == example_requests[0] else example_choice
feature_request = st.text_area(
    "Feature request",
    value=default_text,
    height=80,
    placeholder='e.g. "add input validation to the login form"',
)

col1, col2 = st.columns([1, 5])
with col1:
    run_clicked = st.button("Run pipeline", type="primary", disabled=not api_key_set)
with col2:
    if not api_key_set:
        st.caption("⚠️ Add your OpenAI API key to .env before running.")

if run_clicked and feature_request.strip():
    st.divider()
    st.subheader("Pipeline run")

    progress_col, log_col = st.columns([1, 2])

    with log_col:
        st.caption("Live agent log")
        log_placeholder = st.empty()

    with progress_col:
        st.caption("Status")
        status_placeholder = st.empty()
        status_placeholder.info("Running... this may take 10-60 seconds depending on complexity.")

    with st.spinner("Planner → Coder → Tester → Fixer running..."):
        try:
            state, full_log = run_pipeline_streaming(feature_request.strip(), log_placeholder)
            run_succeeded = True
        except Exception as e:
            run_succeeded = False
            status_placeholder.error(f"Pipeline crashed: {e}")
            state = None

    if run_succeeded and state is not None:
        with progress_col:
            if state.escalated:
                status_placeholder.warning(f"Escalated to human: {state.escalation_reason}")
            else:
                status_placeholder.success("All subtasks completed successfully")

        st.subheader("Subtask summary")
        for task in state.subtasks:
            icon = {"done": "✅", "failed": "❌", "in_progress": "🔄", "pending": "⏳"}.get(
                task.status, "❓"
            )
            st.write(f"{icon} **{task.description}** — attempts: {task.attempts}")

        # Save to run history for this session
        st.session_state.run_history.insert(0, {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "feature_request": feature_request.strip(),
            "subtasks": [(t.description, t.status, t.attempts) for t in state.subtasks],
            "escalated": state.escalated,
        })

        st.subheader("Updated workspace files")
        updated_files = get_workspace_files()
        tabs = st.tabs(updated_files) if updated_files else []
        for tab, fname in zip(tabs, updated_files):
            with tab:
                st.code(read_workspace_file(fname), language="python", line_numbers=True)

elif run_clicked:
    st.warning("Please enter a feature request first.")

# ----------------------------------------------------------------------------
# Run history (this session only)
# ----------------------------------------------------------------------------
if st.session_state.run_history:
    st.divider()
    st.subheader("Session run history")
    for run in st.session_state.run_history:
        with st.expander(f"{run['timestamp']} — {run['feature_request'][:60]}"):
            st.write(f"Escalated: {run['escalated']}")
            for desc, status, attempts in run["subtasks"]:
                st.write(f"- [{status}] {desc} (attempts: {attempts})")