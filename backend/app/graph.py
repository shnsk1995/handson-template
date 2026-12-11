"""The multi-agent graph: one supervisor that routes, several specialists that act.

    user message -> supervisor -> ONE specialist (a ReAct agent with tools) -> reply

The specialists, their prompts and their tools come from the scenario package
(backend/scenarios/<SCENARIO>/). You should not need to change this file
to build your use case. Change the scenario package instead.
"""
from __future__ import annotations

import importlib
from functools import lru_cache

from langchain_aws import ChatBedrockConverse
from langchain_core.messages import SystemMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.managed import RemainingSteps
from langgraph.prebuilt import create_react_agent
from pydantic import BaseModel, Field

from . import config


class State(MessagesState):
    route: str
    user_id: str
    remaining_steps: RemainingSteps  # stops a specialist from looping forever


class Route(BaseModel):
    """Which specialist should handle the latest user message."""
    agent: str = Field(description="Exactly one of the specialist names listed in the instructions")


def load_scenario():
    return importlib.import_module(f"scenarios.{config.SCENARIO}")


def make_llm():
    if not config.MODEL_ID:
        raise RuntimeError("MODEL_ID is not set. Set it to a Bedrock model or inference profile ID (see README).")
    # No temperature: some newer models reject it, and the default works well for tool use.
    return ChatBedrockConverse(model=config.MODEL_ID, region_name=config.AWS_REGION)


def make_checkpointer():
    if not config.CHECKPOINT_TABLE:
        return InMemorySaver()  # local runs: memory lives until you stop uvicorn
    from langgraph_checkpoint_aws import DynamoDBSaver
    return DynamoDBSaver(
        table_name=config.CHECKPOINT_TABLE,
        region_name=config.AWS_REGION,
        ttl_seconds=config.MEMORY_TTL_SECONDS,
    )


@lru_cache(maxsize=1)
def build_graph():
    scenario = load_scenario()
    specialists = scenario.SPECIALISTS
    names = [s["name"] for s in specialists]
    llm = make_llm()

    menu = "\n".join(f"- {s['name']}: {s['description']}" for s in specialists)
    router_prompt = (
        f"You route messages for {scenario.ASSISTANT_NAME}.\n"
        f"Pick the ONE specialist best suited to the user's latest message.\n"
        f"Specialists:\n{menu}\n"
        f"If unsure, pick {names[0]}."
    )
    router = llm.with_structured_output(Route)

    def supervisor(state: State):
        recent = state["messages"][-6:]  # the last few turns are enough to route
        try:
            choice = router.invoke([SystemMessage(router_prompt), *recent]).agent
        except Exception:
            choice = names[0]
        return {"route": choice if choice in names else names[0]}

    builder = StateGraph(State)
    builder.add_node("supervisor", supervisor)

    for spec in specialists:
        def make_node(spec=spec):
            def prompt(state: State):
                system = (
                    f"{scenario.SHARED_RULES}\n\n{spec['prompt']}\n\n"
                    f"The signed-in user's ID is {state.get('user_id') or 'unknown'}. "
                    f"Use it whenever a tool needs a user_id. Never ask the user for it."
                )
                return [SystemMessage(system), *state["messages"]]

            agent = create_react_agent(llm, spec["tools"], prompt=prompt, state_schema=State)

            def node(state: State):
                before = len(state["messages"])
                result = agent.invoke(state)
                return {"messages": result["messages"][before:]}
            return node

        builder.add_node(spec["name"], make_node())
        builder.add_edge(spec["name"], END)

    builder.add_edge(START, "supervisor")
    builder.add_conditional_edges("supervisor", lambda s: s["route"], {n: n for n in names})
    return builder.compile(checkpointer=make_checkpointer())
