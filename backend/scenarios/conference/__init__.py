"""Conference assistant: find sessions and speakers, build a personal agenda, venue info.

Starting point only. See the TODO lines for features from the requirements (C1 to C7).
"""
from .. import COMMON_RULES
from .tools import add_to_agenda, get_speaker, get_venue_info, my_agenda, remove_from_agenda, search_sessions

ASSISTANT_NAME = "DevSummit 2026 assistant"
GREETING = "Welcome to DevSummit! Ask me about sessions, speakers, your agenda or the venue."
DEMO_USERS = [
    {"id": "A-001", "name": "Riya (into AI)"},
    {"id": "A-002", "name": "Tom (into cloud)"},
    {"id": "A-003", "name": "Mei (first-timer)"},
]
SHARED_RULES = COMMON_RULES

SPECIALISTS = [
    {
        "name": "sessions",
        "description": "Finding talks and workshops by topic, time, track or speaker, and speaker bios.",
        "prompt": "You help attendees find sessions and learn about speakers.",
        "tools": [search_sessions, get_speaker],
        # TODO: recommend sessions based on the attendee's interests
    },
    {
        "name": "agenda",
        "description": "Adding or removing sessions from the attendee's personal agenda and showing it.",
        "prompt": "You manage the attendee's agenda. Warn about time clashes. Confirm before changes.",
        "tools": [search_sessions, add_to_agenda, remove_from_agenda, my_agenda],
    },
    {
        "name": "venue",
        "description": "Rooms, floor map, Wi-Fi, food, parking and other venue logistics.",
        "prompt": "You answer questions about the venue and logistics.",
        "tools": [get_venue_info],
    },
]
