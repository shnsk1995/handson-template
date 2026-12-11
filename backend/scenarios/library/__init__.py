"""Library assistant: search the catalog, place holds, see and renew loans, library info.

Starting point only. See the TODO lines for features from the requirements (L1 to L8).
"""
from .. import COMMON_RULES
from .tools import get_library_info, my_loans, place_hold, renew_loan, search_catalog

ASSISTANT_NAME = "Maple Street Library assistant"
GREETING = "Hello! I can help you find books, place holds, and check or renew your loans."
DEMO_USERS = [
    {"id": "P-001", "name": "Sam (has an overdue book)"},
    {"id": "P-002", "name": "Ana"},
    {"id": "P-003", "name": "Jordan (at hold limit)"},
]
SHARED_RULES = COMMON_RULES

SPECIALISTS = [
    {
        "name": "catalog",
        "description": "Finding books by title, author, subject or genre, and checking if copies are available.",
        "prompt": "You help people find books. Search the catalog and say how many copies are available.",
        "tools": [search_catalog],
        # TODO: recommendations based on a book the user liked
    },
    {
        "name": "account",
        "description": "Holds, current loans, due dates, renewals and fines for the signed-in patron.",
        "prompt": "You manage the patron's account: loans, holds and renewals. Confirm before placing a hold or renewing.",
        "tools": [search_catalog, place_hold, my_loans, renew_loan],
        # TODO: cancel a hold; show fines
    },
    {
        "name": "info",
        "description": "Opening hours, branch address, borrowing rules and library policies.",
        "prompt": "You answer questions about the library: hours, rules, loan limits.",
        "tools": [get_library_info],
    },
]
