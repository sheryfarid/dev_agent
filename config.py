import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Model selection per agent — mini for cheaper/simpler steps
PLANNER_MODEL = "gpt-4o"
CODER_MODEL = "gpt-4o"
TESTER_MODEL = "gpt-4o-mini"
FIXER_MODEL = "gpt-4o"

# Safety limits — prevents infinite loops, the #1 failure mode of agent pipelines
MAX_RETRIES_PER_SUBTASK = 3
GLOBAL_MAX_ITERATIONS = 20
SANDBOX_TIMEOUT_SECONDS = 30

# Paths
WORKSPACE_DIR = "workspace"   # the target codebase the agent edits
LOGS_DIR = "logs"

# If True, asks for a keypress before applying any file write
REQUIRE_CONFIRMATION = True
