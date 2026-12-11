"""Tools for the gym scenario."""
from datetime import date, datetime

from langchain_core.tools import tool

from app import db


def _spots_left(cls: dict) -> int:
    booked = [b for b in db.list_items("bookings") if b["class_id"] == cls["id"] and b["status"] == "booked"]
    return int(cls["capacity"]) - len(booked)


@tool
def list_classes(day: str = "", class_type: str = "", level: str = "") -> dict:
    """List upcoming classes. All filters optional.
    day: YYYY-MM-DD. class_type: e.g. "yoga", "spin", "hiit". level: "beginner", "intermediate", "advanced"."""
    today = date.today().isoformat()
    out = []
    for c in db.list_items("classes"):
        if c["date"] < today or (day and c["date"] != day):
            continue
        if class_type and class_type.lower() not in c["type"].lower():
            continue
        if level and level.lower() != c.get("level", "").lower():
            continue
        out.append({**c, "spots_left": _spots_left(c)})
    out.sort(key=lambda c: (c["date"], c["start_time"]))
    return {"today": today, "classes": out[:20]}


@tool
def book_class(user_id: str, class_id: str) -> dict:
    """Book a spot in a class for the member. Call only after the user confirmed."""
    cls = db.get_item("classes", class_id)
    if not cls:
        return {"error": f"No class {class_id}."}
    member = db.get_item("members", user_id) or {}
    if cls.get("premium_only") and member.get("plan") != "Premium":
        return {"error": "This class is for Premium members only."}
    mine = [b for b in db.list_items("bookings") if b["user_id"] == user_id and b["status"] == "booked"]
    if any(b["class_id"] == class_id for b in mine):
        return {"error": "You are already booked in this class."}
    if _spots_left(cls) <= 0:
        return {"error": "This class is full."}
    booking_id = db.next_id("bookings", "B-")
    booking = {"user_id": user_id, "class_id": class_id, "class_name": cls["name"], "date": cls["date"],
               "start_time": cls["start_time"], "status": "booked"}
    db.put_item("bookings", booking_id, booking)
    return {"booking_id": booking_id, **booking}


@tool
def my_bookings(user_id: str) -> list[dict]:
    """The member's upcoming booked classes."""
    today = date.today().isoformat()
    return sorted([b for b in db.list_items("bookings")
                   if b["user_id"] == user_id and b["status"] == "booked" and b["date"] >= today],
                  key=lambda b: (b["date"], b["start_time"]))


@tool
def cancel_booking(user_id: str, booking_id: str) -> dict:
    """Cancel a booking. Must be at least 2 hours before the class. Call only after the user confirmed."""
    b = db.get_item("bookings", booking_id)
    if not b or b["user_id"] != user_id or b["status"] != "booked":
        return {"error": f"No active booking {booking_id}."}
    starts = datetime.fromisoformat(f"{b['date']}T{b['start_time']}")
    if (starts - datetime.now()).total_seconds() < 2 * 3600:
        return {"error": "Classes can only be cancelled at least 2 hours before they start."}
    b["status"] = "cancelled"
    db.put_item("bookings", booking_id, b)
    return {"booking_id": booking_id, "status": "cancelled"}


@tool
def get_gym_info(topic: str = "") -> dict:
    """Gym facts: hours, plans, policies. topic is optional."""
    return db.get_item("info", "gym") or {}
