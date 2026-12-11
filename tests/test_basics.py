"""Basic checks that run in GitHub Actions before every deploy (no AWS calls).

Add your own tests for your tools, for example:
    def test_cannot_cancel_ready_order(): ...
Ask Claude Code: "write pytest tests for the tools in backend/scenarios/<name>/tools.py".
"""
import importlib

import pytest

from app import config, db

SCENARIOS = ["restaurant", "library", "gym", "conference"]


@pytest.mark.parametrize("name", SCENARIOS)
def test_scenario_has_required_parts(name):
    s = importlib.import_module(f"scenarios.{name}")
    assert s.ASSISTANT_NAME and s.GREETING and s.DEMO_USERS
    names = [spec["name"] for spec in s.SPECIALISTS]
    assert len(names) == len(set(names)), "specialist names must be unique"
    for spec in s.SPECIALISTS:
        assert spec["description"] and spec["prompt"] and spec["tools"]


def test_active_scenario_data_loads():
    s = importlib.import_module(f"scenarios.{config.SCENARIO}")
    assert s  # imports fine
    collections = ["menu_items", "books", "classes", "sessions"]
    assert any(db.list_items(c) for c in collections), "run scripts/generate.py first"


def test_graph_builds():
    from app.graph import build_graph
    graph = build_graph()
    assert "supervisor" in graph.get_graph().nodes
