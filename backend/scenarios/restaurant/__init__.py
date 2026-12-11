"""Restaurant ordering assistant: browse the menu, place and track pickup orders, restaurant info.

Starting point only. See the TODO lines for features from the requirements (R1 to R10).
"""
from .. import COMMON_RULES
from .tools import cancel_order, get_order, get_restaurant_info, list_my_orders, place_order, search_menu

ASSISTANT_NAME = "Basil & Bun ordering assistant"
GREETING = "Hi! I can show you the menu, take a pickup order, or check on an order. What would you like?"
DEMO_USERS = [
    {"id": "U-001", "name": "Maya (vegetarian)"},
    {"id": "U-002", "name": "Leo"},
    {"id": "U-003", "name": "Priya (nut allergy)"},
]
SHARED_RULES = COMMON_RULES + "\n- Always mention allergens when someone says they have an allergy."

SPECIALISTS = [
    {
        "name": "menu",
        "description": "Questions about dishes, prices, ingredients, dietary tags and allergens.",
        "prompt": "You are the menu expert. Search the menu and recommend dishes that fit what the user asks for.",
        "tools": [search_menu],
        # TODO: add a tool for daily specials, or combos
    },
    {
        "name": "orders",
        "description": "Placing, viewing, tracking or cancelling a pickup order.",
        "prompt": (
            "You take and manage pickup orders. Look up items with search_menu to get their IDs. "
            "Show the items and total, ask to confirm, then place the order."
        ),
        "tools": [search_menu, place_order, get_order, list_my_orders, cancel_order],
        # TODO: modify an order before it is being prepared; pickup time slots
    },
    {
        "name": "info",
        "description": "Opening hours, location, parking, policies and anything about the restaurant itself.",
        "prompt": "You answer questions about the restaurant: hours, address, policies.",
        "tools": [get_restaurant_info],
    },
]
