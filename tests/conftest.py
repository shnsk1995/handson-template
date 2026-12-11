import os
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(BACKEND))

# Tests run fully offline: local JSON data and in-memory conversation memory.
os.environ.setdefault("SCENARIO", "restaurant")
os.environ["DATA_TABLE"] = ""
os.environ["CHECKPOINT_TABLE"] = ""
os.environ.setdefault("AWS_REGION", "us-east-1")
os.environ.setdefault("AWS_DEFAULT_REGION", "us-east-1")
os.environ.setdefault("MODEL_ID", "test-model")  # tests never call Bedrock
