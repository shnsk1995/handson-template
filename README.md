# Multi-agent assistant: hackathon starter

One starting point for all four use cases: **restaurant**, **library**, **gym**, **conference**.
You pick one, make it your own with Claude Code, and GitHub Actions deploys it to AWS.

```
React chat (S3 + CloudFront)  ->  Lambda Function URL  ->  FastAPI + LangGraph  ->  Amazon Bedrock
                                                              |
                                                      DynamoDB (data + conversation memory)
```

The supervisor reads each message and sends it to ONE specialist. Each specialist is a
small agent with its own prompt and tools. Memory is kept per user and per session.

## What is in the repo

| Path | What it is |
|---|---|
| `backend/app/` | FastAPI app (`main.py`), the LangGraph graph (`graph.py`), DynamoDB helpers (`db.py`). You rarely need to change these. |
| `backend/scenarios/<name>/` | **Your use case.** `__init__.py` lists the specialists and their prompts. `tools.py` has the tools. |
| `scripts/generate.py` | Makes sample data in `data/<name>.json`. Extend it with Claude Code. |
| `scripts/seed.py` | Loads that data into DynamoDB (the workflow runs it on every deploy). |
| `frontend/` | React (Vite) chat with a "Signed in as" menu to switch demo users. |
| `template.yaml` | CloudFormation: Lambda + Function URL, 2 DynamoDB tables, IAM role, S3 + CloudFront. |
| `.github/workflows/deploy.yml` | Test, build, `cloudformation package` + `deploy`, seed, upload UI. |
| `.github/workflows/destroy.yml` | Deletes your stack after the event (run it by hand). |
| `tests/` | Offline tests that run before each deploy. |
| `CLAUDE.md` | Project rules Claude Code reads automatically. |

## 1. Set up your repo (10 minutes)

1. On this repo's GitHub page, click **Use this template › Create a new repository**. Make it **private**.
2. In the repo: **Settings > Secrets and variables > Actions**.
3. **Secrets** tab (your instructor gives you these):
   - `AWS_ACCESS_KEY_ID`
   - `AWS_SECRET_ACCESS_KEY`
4. **Variables** tab:

| Variable | Example | Notes |
|---|---|---|
| `AWS_REGION` | `us-east-1` | Region where Bedrock models are enabled |
| `PARTICIPANT_ID` | `hari` | **Lowercase** letters, numbers, dashes only. Must be unique in the class. |
| `SCENARIO` | `restaurant` | `restaurant`, `library`, `gym` or `conference` |
| `MODEL_ID` | e.g. `us.anthropic.claude-haiku-4-5-20251001-v1:0` | A model enabled in **your** account. See "Choosing a model" below |
| `ARTIFACT_BUCKET` | `hk-hari-artifacts-20261211` | Globally unique S3 name. Created on first deploy if missing. |

Never put keys in code, in chat, or in a commit. If a key leaks, tell the instructor right away.

## 2. Run it on your laptop

Requires Python 3.12, Node 20, and AWS credentials in your terminal that can call Bedrock.

```bash
python scripts/generate.py restaurant          # writes data/restaurant.json

cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt pytest
export SCENARIO=restaurant MODEL_ID=<your model id> AWS_REGION=us-east-1
uvicorn app.main:app --reload --port 8000      # http://localhost:8000/docs

# in a second terminal
cd frontend && npm install && npm run dev       # http://localhost:5173
```

Locally, data comes from `data/<scenario>.json` and memory lives in RAM (nothing is written to AWS).
Run the tests with `cd backend && python -m pytest -q ../tests`.

## 3. Deploy

Push to `main`. Watch **Actions**. When it finishes, the run summary shows your **App** URL.
First deploy takes about 5 to 8 minutes (CloudFront is slow to create). Later deploys take 2 to 3.

## 4. Build your use case

Work in `backend/scenarios/<your scenario>/` and `scripts/generate.py`. Good Claude Code prompts:

- "Read CLAUDE.md and backend/scenarios/gym. Plan how to add a waitlist when a class is full. Don't write code yet."
- "Add 30 more realistic menu items to the restaurant generator, including 3 sold-out items."
- "Write pytest tests for every tool in backend/scenarios/library/tools.py."

To add a specialist: write its tools in `tools.py`, then add an entry to `SPECIALISTS`
(name, description, prompt, tools). The description is what the supervisor uses to route.

## Choosing a model

The code works with any Bedrock model that supports tool use. Which models you can use depends on
the AWS **account and region**, so your instructor will tell you which IDs work for this event.

1. Test the model in **Bedrock console > Playgrounds > Chat**, in the same region as `AWS_REGION`.
2. Copy its **inference profile ID** from **Bedrock > Cross-region inference**. It starts with a region prefix
   such as `us.`, `eu.` or `apac.`. The bare model ID (starting `anthropic.`) usually fails with
   "on-demand throughput isn't supported".
3. Put it in the `MODEL_ID` repo variable and push (or re-run Deploy). Changing models needs no code change.

Examples of IDs (availability varies by account):

| Model | Example MODEL_ID | Notes |
|---|---|---|
| Claude Haiku 5.5 | `us.anthropic.claude-haiku-5-5` | Newest, fast. Some accounts need AWS approval first. |
| Claude Sonnet 5.5 | `us.anthropic.claude-sonnet-5-5` | Stronger reasoning, slower. Same approval note. |
| Claude Haiku 4.5 | `us.anthropic.claude-haiku-4-5-20251001-v1:0` | Fast, low cost, good tool use. |
| Claude Sonnet 4.5 | `us.anthropic.claude-sonnet-4-5-20250929-v1:0` | Stronger reasoning, slower. |
| Amazon Nova Pro | `us.amazon.nova-pro-v1:0` | Amazon's mid-size model. |
| Amazon Nova Lite | `us.amazon.nova-lite-v1:0` | Very cheap. Weaker tool use, keep prompts simple. |

| Error in the logs | Meaning |
|---|---|
| `... not available for this account` | The account is not approved for that model. Pick another, or ask AWS. |
| `... on-demand throughput isn't supported` | Add the region prefix: use the inference profile ID. |
| `... model identifier is invalid` | Typo, or the model is not offered in that region. |

## Troubleshooting

| Symptom | Where to look / fix |
|---|---|
| Workflow fails at "Check repo variables" | A variable is missing. See step 1. |
| `InsufficientCapabilities` | `--capabilities CAPABILITY_IAM` was removed from the workflow. Put it back. |
| Stack is `ROLLBACK_COMPLETE` | Read the Events tab in the CloudFormation console. Delete the stack, fix, push again. |
| `BucketAlreadyExists` | Your `ARTIFACT_BUCKET` name is taken. Pick another. |
| UI says "Cannot reach the API" | Open the API URL + `health` in a browser. Check CloudWatch logs: `/aws/lambda/hk-<id>-chat`. |
| Chat returns 500 | CloudWatch logs show the Python error. Often a model access problem. |
| Answers are slow | Normal for the first request after a deploy (cold start). Haiku is faster than Sonnet. |

## Clean up (before you leave today)

1. **Record your app working first.** Take screenshots or a short screen recording. Your live URL stops working after cleanup.
2. **Delete your AWS stack:** Actions > **Destroy (delete my stack)** > Run workflow, type `delete`.
   This removes Lambda, both DynamoDB tables, CloudFront and the site bucket.
3. **Delete your artifacts bucket:** in the S3 console, open the bucket named in `ARTIFACT_BUCKET`,
   click **Empty**, then **Delete**. The stack does not own this bucket, so Destroy leaves it behind.
4. **Remove the AWS secrets:** Settings > Secrets and variables > Actions > delete
   `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`.
5. **Check:** in the CloudFormation console, your stack `hk-<your id>` shows `DELETE_COMPLETE` or is gone.

The event access keys are deactivated after the event, so anything left running would stop working anyway.

## Make your repo public (for your resume)

Do every step before you change the visibility.

1. **No secrets in the settings:** both AWS secrets are deleted (step 4 above).
2. **No secrets in the history.** Every old commit becomes public, not just the latest files. Scan everything:
   ```bash
   git log -p --all | grep -nE "AKIA[0-9A-Z]{16}|aws_secret_access_key"
   # or, more thorough: https://github.com/gitleaks/gitleaks
   gitleaks git .
   ```
   If anything is found, **tell the instructor and do not publish this repo.** Make a new repo and copy the
   current files into it (not the history).
3. **No private files:** no `.env`, no real names, emails or personal data. The sample data is generated, so it is fine.
4. **Turn off deployment:** Actions > Deploy > `...` > **Disable workflow**. The stack and keys no longer exist.
5. **Protect `main`:** Settings > Rules > Rulesets > New ruleset > **New branch ruleset**, set it to **Active**,
   target the default branch, and tick **Restrict deletions**, **Require a pull request before merging** and
   **Block force pushes**.
6. **Rewrite the top of this README** for someone seeing it for the first time: what your assistant does,
   who it is for, a screenshot or GIF, the architecture, the tech stack, and what you built yourself.
7. **Go public:** Settings > General > Danger Zone > **Change visibility** > Public.

Once the repo is public, GitHub push protection blocks pushes that contain supported secrets, such as AWS keys.
