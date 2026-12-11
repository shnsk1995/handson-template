"""FastAPI app. Runs locally with uvicorn and on AWS Lambda through Mangum.

Endpoints
  GET  /health   -> {"ok": true, "scenario": ..., "model": ...}
  GET  /config   -> assistant name, greeting and demo users for the UI
  POST /chat     -> {"user_id", "session_id", "message"} returns {"reply", "agent"}
"""
from __future__ import annotations

import logging
import time
import uuid

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from langchain_core.messages import AIMessage, HumanMessage
from mangum import Mangum
from pydantic import BaseModel, Field

from . import config
from .graph import build_graph, load_scenario

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("chat")

app = FastAPI(title="Hackathon assistant")

# On AWS, CORS is handled by the Lambda Function URL (see template.yaml).
# Adding it here too would send duplicate headers, so only enable it locally.
if not config.RUNNING_IN_LAMBDA:
    app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class ChatRequest(BaseModel):
    user_id: str = Field(min_length=1, max_length=64)
    session_id: str = Field(default_factory=lambda: uuid.uuid4().hex, max_length=64)
    message: str = Field(min_length=1, max_length=4000)


class ChatResponse(BaseModel):
    reply: str
    agent: str
    session_id: str


@app.get("/health")
def health():
    return {"ok": True, "scenario": config.SCENARIO, "model": config.MODEL_ID}


@app.get("/config")
def ui_config():
    s = load_scenario()
    return {"assistant_name": s.ASSISTANT_NAME, "greeting": s.GREETING, "users": s.DEMO_USERS}


def _text(message) -> str:
    content = message.content
    if isinstance(content, str):
        return content
    return "".join(part.get("text", "") for part in content if isinstance(part, dict))


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    started = time.time()
    graph = build_graph()
    # One conversation per user + session, so two users never share memory.
    thread = {"configurable": {"thread_id": f"{req.user_id}:{req.session_id}"}}
    try:
        result = graph.invoke(
            {"messages": [HumanMessage(req.message)], "user_id": req.user_id},
            thread,
        )
    except Exception as err:
        log.exception("chat failed")
        if "on-demand throughput" in str(err):
            log.error("HINT: MODEL_ID needs a region prefix (an inference profile), e.g. us.%s", config.MODEL_ID)
        elif "not available for this account" in str(err) or "AccessDenied" in type(err).__name__:
            log.error("HINT: model %s is not enabled for this account/region. Test it in Bedrock > Playgrounds.", config.MODEL_ID)
        raise HTTPException(status_code=500, detail="Sorry, something went wrong. Check the logs.")

    last_ai = next((m for m in reversed(result["messages"]) if isinstance(m, AIMessage) and _text(m)), None)
    reply = _text(last_ai) if last_ai else "Sorry, I could not answer that."
    agent = result.get("route", "unknown")
    log.info("user=%s agent=%s seconds=%.1f", req.user_id, agent, time.time() - started)
    return ChatResponse(reply=reply, agent=agent, session_id=req.session_id)


# Lambda entry point (Handler: app.main.handler in template.yaml)
handler = Mangum(app, lifespan="off")
