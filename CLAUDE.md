# Project rules for Claude Code

This is a hackathon starter: a chat assistant built with FastAPI + LangGraph, deployed to AWS
with CloudFormation through GitHub Actions. Read README.md for the full picture.

## Where things go
- My use case lives in `backend/scenarios/<SCENARIO>/`. Put new tools in `tools.py` and register
  specialists in `__init__.py` (`SPECIALISTS`). Keep `backend/app/` generic.
- Sample data comes from `scripts/generate.py` -> `data/<scenario>.json`. Every record needs a unique `id`.
- All data uses the helpers in `backend/app/db.py` (`list_items`, `get_item`, `put_item`, `next_id`).
  Do not create new DynamoDB tables; use a new collection name instead.
- Infrastructure changes go in `template.yaml` only. Keep it plain CloudFormation (no SAM, no CDK).

## How to write tools
- Use `@tool` from `langchain_core.tools`, with a clear docstring: the model reads it.
- Tools that act for a user take `user_id` and must check the record belongs to that user.
- Validate inputs and return `{"error": "plain English message"}` instead of raising.
- Tools that change data must say "Call only after the user confirmed" in the docstring.

## Working style
- Plan first, then code. Show me the plan before editing more than one file.
- Keep code simple and readable for beginners. Small functions, short comments.
- After changes, run: `cd backend && python -m pytest -q ../tests`. Add a test for each new tool.
- Never put AWS keys, secrets or personal data in code, comments or commits.
- Do not change `.github/workflows/deploy.yml` unless I ask.
