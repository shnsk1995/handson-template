"""Gym class booking assistant: browse the schedule, book and cancel classes, membership info.

Starting point only. See the TODO lines for features from the requirements (G1 to G8).
"""
from .. import COMMON_RULES
from .tools import book_class, cancel_booking, get_gym_info, list_classes, my_bookings

ASSISTANT_NAME = "PulseFit class booking assistant"
GREETING = "Hey! Want to find a class, book a spot, or check your bookings?"
DEMO_USERS = [
    {"id": "M-001", "name": "Chris (Premium)"},
    {"id": "M-002", "name": "Dana (Basic)"},
    {"id": "M-003", "name": "Eli (beginner)"},
]
SHARED_RULES = COMMON_RULES + "\n- Dates are in YYYY-MM-DD format. Today's date is in each class list result."

SPECIALISTS = [
    {
        "name": "schedule",
        "description": "Finding classes by day, type, level or instructor and checking open spots.",
        "prompt": "You help members find classes. Show time, instructor, level and spots left.",
        "tools": [list_classes],
    },
    {
        "name": "bookings",
        "description": "Booking a class, cancelling a booking, or seeing the member's bookings.",
        "prompt": "You book and cancel classes for the member. Confirm before booking or cancelling.",
        "tools": [list_classes, book_class, my_bookings, cancel_booking],
        # TODO: waitlist when a class is full
    },
    {
        "name": "info",
        "description": "Membership plans, gym hours, cancellation policy, facilities.",
        "prompt": "You answer questions about the gym, plans and policies.",
        "tools": [get_gym_info],
    },
]
