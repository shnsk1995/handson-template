"""Tiny helpers for the one DynamoDB data table.

Every use case stores all its records in ONE table:
  pk = the collection name, for example "menu_items" or "orders"
  sk = the record's ID, for example "M-001" or "O-1001"

The data sets are small (tens of rows), so tools can read a whole
collection and filter it in Python. That keeps the code easy to read.

Local mode: if DATA_TABLE is not set, records are loaded from
data/<scenario>.json into memory instead. Changes are lost on restart.
"""
from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path
from typing import Any

import boto3
from boto3.dynamodb.conditions import Key

from . import config

_table = None
_local: dict[str, dict[str, dict]] | None = None


def _local_store() -> dict[str, dict[str, dict]]:
    global _local
    if _local is None:
        path = Path(__file__).resolve().parents[2] / "data" / f"{config.SCENARIO}.json"
        if not path.exists():
            raise RuntimeError(f"No DATA_TABLE set and no local data at {path}. Run scripts/generate.py first.")
        raw = json.loads(path.read_text())
        _local = {col: {str(r["id"]): r for r in rows} for col, rows in raw.items()}
    return _local


def table():
    global _table
    if _table is None:
        _table = boto3.resource("dynamodb", region_name=config.AWS_REGION).Table(config.DATA_TABLE)
    return _table


def _plain(value: Any) -> Any:
    """Convert DynamoDB Decimals back to int/float so results are JSON friendly."""
    if isinstance(value, list):
        return [_plain(v) for v in value]
    if isinstance(value, dict):
        return {k: _plain(v) for k, v in value.items() if k not in ("pk", "sk")}
    if isinstance(value, Decimal):
        return int(value) if value == value.to_integral_value() else float(value)
    return value


def _dynamo(value: Any) -> Any:
    """Convert floats to Decimal, which DynamoDB requires."""
    if isinstance(value, list):
        return [_dynamo(v) for v in value]
    if isinstance(value, dict):
        return {k: _dynamo(v) for k, v in value.items()}
    if isinstance(value, float):
        return Decimal(str(value))
    return value


def list_items(collection: str) -> list[dict]:
    """Return every record in a collection."""
    if not config.DATA_TABLE:
        return [dict(r) for r in _local_store().get(collection, {}).values()]
    items, kwargs = [], {"KeyConditionExpression": Key("pk").eq(collection)}
    while True:
        page = table().query(**kwargs)
        items.extend(page.get("Items", []))
        if "LastEvaluatedKey" not in page:
            return [_plain(i) for i in items]
        kwargs["ExclusiveStartKey"] = page["LastEvaluatedKey"]


def get_item(collection: str, item_id: str) -> dict | None:
    """Return one record, or None if it does not exist."""
    if not config.DATA_TABLE:
        found = _local_store().get(collection, {}).get(str(item_id))
        return dict(found) if found else None
    item = table().get_item(Key={"pk": collection, "sk": str(item_id)}).get("Item")
    return _plain(item) if item else None


def put_item(collection: str, item_id: str, data: dict) -> None:
    """Create or replace one record. Always include "id" in data."""
    data = {**data, "id": str(item_id)}
    if not config.DATA_TABLE:
        _local_store().setdefault(collection, {})[str(item_id)] = data
        return
    table().put_item(Item=_dynamo({**data, "pk": collection, "sk": str(item_id)}))


def next_id(collection: str, prefix: str, start: int = 1001) -> str:
    """Make the next readable ID, like O-1001, O-1002. Fine for a demo, not for high traffic."""
    numbers = [int(i["id"].split("-")[-1]) for i in list_items(collection) if str(i.get("id", "")).startswith(prefix)]
    return f"{prefix}{max(numbers, default=start - 1) + 1}"
