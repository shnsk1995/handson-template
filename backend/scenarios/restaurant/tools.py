"""Tools for the restaurant scenario. Each tool is a small Python function.

The docstring is what the model reads to decide when and how to call it,
so keep it clear. Return plain dicts or lists, or {"error": "..."}.
"""
from datetime import datetime, timezone

from langchain_core.tools import tool

from app import db


@tool
def search_menu(query: str = "", dietary_tag: str = "", exclude_allergen: str = "") -> list[dict]:
    """Search menu items.
    query: words to match in the name or description (empty = everything).
    dietary_tag: optional, e.g. "vegetarian", "vegan", "gluten-free".
    exclude_allergen: optional, e.g. "nuts", "dairy". Items containing it are removed."""
    q = query.lower().strip()
    results = []
    for item in db.list_items("menu_items"):
        text = f"{item['name']} {item.get('description', '')} {item.get('category', '')}".lower()
        if q and not any(word in text for word in q.split()):
            continue
        if dietary_tag and dietary_tag.lower() not in [t.lower() for t in item.get("dietary_tags", [])]:
            continue
        if exclude_allergen and exclude_allergen.lower() in [a.lower() for a in item.get("allergens", [])]:
            continue
        if not item.get("available", True):
            continue
        results.append(item)
    return results[:15]


@tool
def place_order(user_id: str, items: list[dict], pickup_time: str = "ASAP") -> dict:
    """Place a pickup order. Only call this after the user confirmed.
    items: list of {"item_id": "M-001", "quantity": 2}.
    pickup_time: "ASAP" or a time like "18:30"."""
    lines, total = [], 0.0
    for entry in items:
        menu_item = db.get_item("menu_items", entry.get("item_id", ""))
        if not menu_item or not menu_item.get("available", True):
            return {"error": f"Item {entry.get('item_id')} is not on the menu right now."}
        qty = int(entry.get("quantity", 1))
        if qty < 1 or qty > 20:
            return {"error": "Quantity must be between 1 and 20."}
        lines.append({"item_id": menu_item["id"], "name": menu_item["name"], "quantity": qty, "price": menu_item["price"]})
        total += qty * float(menu_item["price"])
    if not lines:
        return {"error": "The order has no items."}
    order_id = db.next_id("orders", "O-")
    order = {
        "user_id": user_id,
        "items": lines,
        "total": round(total, 2),
        "status": "received",
        "pickup_time": pickup_time,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    db.put_item("orders", order_id, order)
    return {"order_id": order_id, **order}


@tool
def get_order(user_id: str, order_id: str) -> dict:
    """Get one order's details and status. Users can only see their own orders."""
    order = db.get_item("orders", order_id)
    if not order or order.get("user_id") != user_id:
        return {"error": f"No order {order_id} found for this user."}
    return order


@tool
def list_my_orders(user_id: str) -> list[dict]:
    """List the user's orders, newest first."""
    orders = [o for o in db.list_items("orders") if o.get("user_id") == user_id]
    return sorted(orders, key=lambda o: o.get("created_at", ""), reverse=True)[:10]


@tool
def cancel_order(user_id: str, order_id: str) -> dict:
    """Cancel an order. Only allowed while the status is "received". Call only after the user confirmed."""
    order = db.get_item("orders", order_id)
    if not order or order.get("user_id") != user_id:
        return {"error": f"No order {order_id} found for this user."}
    if order.get("status") != "received":
        return {"error": f"Order is already {order.get('status')} and can no longer be cancelled."}
    order["status"] = "cancelled"
    db.put_item("orders", order_id, order)
    return {"order_id": order_id, "status": "cancelled"}


@tool
def get_restaurant_info(topic: str = "") -> dict:
    """Restaurant facts: hours, address, phone, parking, policies. topic is optional."""
    info = db.get_item("info", "restaurant") or {}
    return info
