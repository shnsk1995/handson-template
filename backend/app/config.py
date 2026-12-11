"""Settings, read from environment variables.

On AWS these come from the Lambda function's environment (set in template.yaml).
On your laptop, set them in your shell before running uvicorn (see README.md).
"""
import os

AWS_REGION = os.environ.get("AWS_REGION", "us-east-1")
MODEL_ID = os.environ.get("MODEL_ID", "us.anthropic.claude-haiku-5-5")
SCENARIO = os.environ.get("SCENARIO", "restaurant")

# DynamoDB tables. Leave CHECKPOINT_TABLE empty locally to keep memory in RAM.
DATA_TABLE = os.environ.get("DATA_TABLE", "")
CHECKPOINT_TABLE = os.environ.get("CHECKPOINT_TABLE", "")

# How long conversation memory is kept in DynamoDB (seconds). Default: 3 days.
MEMORY_TTL_SECONDS = int(os.environ.get("MEMORY_TTL_SECONDS", str(3 * 24 * 3600)))

# True when the code is running inside AWS Lambda.
RUNNING_IN_LAMBDA = bool(os.environ.get("AWS_LAMBDA_FUNCTION_NAME"))
