"""Tools for the conference scenario."""
from langchain_core.tools import tool

from app import db


@tool
def search_sessions(query: str = "", day: str = "", track: str = "") -> list[dict]:
    """Search sessions. All filters optional.
    query: words in the title, abstract, tags or speaker name. day: YYYY-MM-DD. track: e.g. "AI", "Cloud"."""
    words = query.lower().split()
    out = []
    for s in db.list_items("sessions"):
        text = f"{s['title']} {s.get('abstract', '')} {' '.join(s.get('tags', []))} {s.get('speaker_name', '')}".lower()
        if words and not any(w in text for w in words):
            continue
        if day and s["day"] != day:
            continue
        if track and track.lower() != s.get("track", "").lower():
            continue
        out.append(s)
    return sorted(out, key=lambda s: (s["day"], s["start_time"]))[:15]


@tool
def get_speaker(speaker_id: str) -> dict:
    """A speaker's bio, company and sessions."""
    sp = db.get_item("speakers", speaker_id)
    if not sp:
        return {"error": f"No speaker {speaker_id}."}
    sp["sessions"] = [s["title"] for s in db.list_items("sessions") if s.get("speaker_id") == speaker_id]
    return sp


def _agenda(user_id: str) -> dict:
    return db.get_item("agendas", user_id) or {"session_ids": []}


@tool
def add_to_agenda(user_id: str, session_id: str) -> dict:
    """Add a session to the attendee's agenda. Reports a clash if it overlaps another one.
    Call only after the user confirmed."""
    s = db.get_item("sessions", session_id)
    if not s:
        return {"error": f"No session {session_id}."}
    agenda = _agenda(user_id)
    if session_id in agenda["session_ids"]:
        return {"error": "Already in your agenda."}
    for other_id in agenda["session_ids"]:
        o = db.get_item("sessions", other_id)
        if o and o["day"] == s["day"] and o["start_time"] < s["end_time"] and s["start_time"] < o["end_time"]:
            return {"error": f"Clashes with '{o['title']}' ({o['start_time']}-{o['end_time']}). Remove it first."}
    agenda["session_ids"].append(session_id)
    db.put_item("agendas", user_id, agenda)
    return {"added": s["title"], "count": len(agenda["session_ids"])}


@tool
def remove_from_agenda(user_id: str, session_id: str) -> dict:
    """Remove a session from the attendee's agenda. Call only after the user confirmed."""
    agenda = _agenda(user_id)
    if session_id not in agenda["session_ids"]:
        return {"error": "That session is not in your agenda."}
    agenda["session_ids"].remove(session_id)
    db.put_item("agendas", user_id, agenda)
    return {"removed": session_id}


@tool
def my_agenda(user_id: str) -> list[dict]:
    """The attendee's agenda in time order."""
    sessions = [db.get_item("sessions", sid) for sid in _agenda(user_id)["session_ids"]]
    return sorted([s for s in sessions if s], key=lambda s: (s["day"], s["start_time"]))


@tool
def get_venue_info(topic: str = "") -> dict:
    """Venue facts: rooms, Wi-Fi, food, parking. topic is optional."""
    return db.get_item("info", "venue") or {}
