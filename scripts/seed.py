"""Load data/<scenario>.json into the DynamoDB data table.

    python scripts/seed.py <scenario> <table-name> [region]

Safe to run on every deploy: it overwrites the records in the file and leaves
other records (like orders users created) alone.
"""
import json
import sys
from decimal import Decimal
from pathlib import Path

import boto3


def main():
    if len(sys.argv) < 3:
        sys.exit("Usage: python scripts/seed.py <scenario> <table-name> [region]")
    scenario, table_name = sys.argv[1], sys.argv[2]
    region = sys.argv[3] if len(sys.argv) > 3 else None
    path = Path(__file__).resolve().parents[1] / "data" / f"{scenario}.json"
    if not path.exists():
        print(f"No {path}, nothing to seed.")
        return
    data = json.loads(path.read_text(), parse_float=Decimal)
    table = boto3.resource("dynamodb", region_name=region).Table(table_name)
    count = 0
    with table.batch_writer(overwrite_by_pkeys=["pk", "sk"]) as batch:
        for collection, rows in data.items():
            for row in rows:
                batch.put_item(Item={**row, "pk": collection, "sk": str(row["id"])})
                count += 1
    print(f"Seeded {count} records into {table_name}")


if __name__ == "__main__":
    main()
