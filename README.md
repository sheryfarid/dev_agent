# dev-agent

A CLI tool that takes a plain-English feature request targeted at an existing local codebase and runs it through four specialized AI agents (Planner, Coder, Tester, Fixer) that hand off work via a hand-rolled state machine.

## Architecture

```
Feature Request
      │
      ▼
┌──────────┐
│ Planner  │  Breaks feature into 2-6 ordered, testable subtasks
└────┬─────┘
     │ subtask list
     ▼
┌──────────┐     ┌──────────┐
│  Coder   │────►│  Tester  │
│ (GPT-4o) │     │(GPT-4o-  │
│ reads &  │     │  mini)   │
│ writes   │     │ runs     │
│ files    │     │ pytest   │
└────┬─────┘     └────┬─────┘
     │                │
     │          ┌──────┴──────┐
     │          │  Passed?    │
     │          └──┬───┬──────┘
     │             │   │
     │        Yes  │   │ No
     │             │   │
     │             ▼   ▼
     │        ┌─────────────┐
     │        │   Fixer     │──── loop back to Coder
     │        │  (GPT-4o)   │  with diagnosis
     │        └─────────────┘
     │
     ▼
┌──────────┐
│   Git    │  Checkpoint after each successful subtask
└──────────┘
```

Orchestration is hand-rolled (no LangGraph/CrewAI) to demonstrate understanding of state machine mechanics for agent handoff.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your OpenAI API key
```

## Usage

```bash
python main.py "add input validation to the login form"
```

The tool operates on the codebase in `workspace/`. Edit `config.py` to point `WORKSPACE_DIR` at your target project.

## Safety

- **Git checkpointing:** a commit is created after every successful subtask. If a run goes wrong, use `git reset --hard HEAD~N` to roll back.
- **Retry limits:** each subtask retries up to 3 times before escalating to a human.
- **Global iteration limit:** the pipeline stops after 20 total iterations.
- **Human escalation:** any unrecoverable failure prints a message and stops, leaving the workspace in its last checkpointed state.
- **Confirmation mode:** by default (`REQUIRE_CONFIRMATION = True`), the tool prompts before every file write.

## Cost

A typical run costs approximately $0.10–$0.50 depending on the number of subtasks and retries:

| Agent     | Model       | Approx tokens/run |
|-----------|-------------|-------------------|
| Planner   | gpt-4o      | 500–1,500         |
| Coder     | gpt-4o      | 2,000–10,000      |
| Tester    | gpt-4o-mini | 200–500           |
| Fixer     | gpt-4o      | 500–2,000         |

Models and pricing are configurable in `config.py`.

## Production hardening

The sandbox runner (`tools/sandbox.py`) currently uses subprocess isolation. For production use, replace it with a Docker-based runner that builds a throwaway container per test run — this provides stronger isolation and reproducibility.
