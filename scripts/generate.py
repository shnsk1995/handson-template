"""Make a small, realistic starter data set for one scenario.

    python scripts/generate.py restaurant      -> writes data/restaurant.json

Dates are relative to today, so the data never looks stale.
This is a starting point: ask Claude Code to add more rows, edge cases
(sold-out items, full classes, overdue books) and anything your features need.

File format: {"collection_name": [ {"id": "...", ...}, ... ], ...}
Every record needs a unique "id" inside its collection.
"""
import json
import random
import sys
from datetime import date, timedelta
from pathlib import Path

random.seed(42)  # same data every run
TODAY = date.today()


def d(days: int) -> str:
    return (TODAY + timedelta(days=days)).isoformat()


def restaurant():
    dishes = [
        ("Margherita Flatbread", "Mains", 13.5, ["vegetarian"], ["dairy", "gluten"], "Tomato, mozzarella, basil"),
        ("Basil Chicken Burger", "Mains", 15.0, [], ["gluten", "egg"], "Grilled chicken, basil mayo, brioche bun"),
        ("Black Bean Burger", "Mains", 14.0, ["vegetarian", "vegan"], ["gluten", "soy"], "House black bean patty, vegan bun"),
        ("Thai Peanut Noodles", "Mains", 14.5, ["vegan"], ["nuts", "soy", "gluten"], "Rice noodles, peanut sauce, lime"),
        ("Grilled Salmon Bowl", "Mains", 18.0, ["gluten-free"], ["fish"], "Salmon, brown rice, greens"),
        ("Caesar Salad", "Salads", 10.0, [], ["dairy", "egg", "fish"], "Romaine, parmesan, anchovy dressing"),
        ("Quinoa Power Salad", "Salads", 11.5, ["vegan", "gluten-free"], [], "Quinoa, chickpeas, avocado"),
        ("Truffle Fries", "Sides", 6.5, ["vegetarian", "gluten-free"], ["dairy"], "Parmesan and truffle oil"),
        ("Sweet Potato Fries", "Sides", 5.5, ["vegan", "gluten-free"], [], "With chipotle dip"),
        ("Almond Cake", "Desserts", 7.0, ["vegetarian"], ["nuts", "dairy", "egg"], "Gluten-free almond flour cake"),
        ("Mango Sorbet", "Desserts", 5.0, ["vegan", "gluten-free"], [], "Seasonal, may sell out"),
        ("Fresh Lemonade", "Drinks", 4.0, ["vegan", "gluten-free"], [], "House made"),
    ]
    menu = [{"id": f"M-{i:03d}", "name": n, "category": c, "price": p, "dietary_tags": t, "allergens": a,
             "description": desc, "available": n != "Mango Sorbet"}
            for i, (n, c, p, t, a, desc) in enumerate(dishes, 1)]
    orders = [
        {"id": "O-1001", "user_id": "U-002", "items": [{"item_id": "M-002", "name": "Basil Chicken Burger", "quantity": 1, "price": 15.0}],
         "total": 15.0, "status": "ready", "pickup_time": "12:30", "created_at": f"{d(0)}T11:50:00+00:00"},
        {"id": "O-1002", "user_id": "U-001", "items": [{"item_id": "M-001", "name": "Margherita Flatbread", "quantity": 2, "price": 13.5}],
         "total": 27.0, "status": "received", "pickup_time": "ASAP", "created_at": f"{d(0)}T12:05:00+00:00"},
    ]
    info = [{"id": "restaurant", "name": "Basil & Bun", "address": "120 Main St, Schaumburg, IL",
             "phone": "(847) 555-0142", "hours": "Mon-Sat 11:00-21:00, Sun 12:00-20:00",
             "pickup_policy": "Orders are ready in about 20 minutes. Cancel only before preparation starts.",
             "parking": "Free lot behind the building"}]
    return {"menu_items": menu, "orders": orders, "info": info}


def library():
    titles = [
        ("The Midnight Library", "Matt Haig", "Fiction", ["life choices"]),
        ("Project Hail Mary", "Andy Weir", "Science Fiction", ["space", "survival"]),
        ("Atomic Habits", "James Clear", "Self-help", ["habits", "productivity"]),
        ("Sapiens", "Yuval Noah Harari", "History", ["humanity", "evolution"]),
        ("Educated", "Tara Westover", "Memoir", ["education", "family"]),
        ("Dune", "Frank Herbert", "Science Fiction", ["desert", "politics"]),
        ("The Pragmatic Programmer", "David Thomas, Andrew Hunt", "Technology", ["software", "career"]),
        ("Designing Data-Intensive Applications", "Martin Kleppmann", "Technology", ["databases", "distributed systems"]),
        ("Where the Crawdads Sing", "Delia Owens", "Fiction", ["mystery", "nature"]),
        ("Becoming", "Michelle Obama", "Memoir", ["politics", "family"]),
    ]
    books = [{"id": f"B-{i:03d}", "title": t, "author": a, "genre": g, "subjects": s,
              "copies_total": random.randint(1, 3), "copies_available": random.randint(0, 2)}
             for i, (t, a, g, s) in enumerate(titles, 1)]
    loans = [
        {"id": "LN-1001", "user_id": "P-001", "book_id": "B-002", "title": "Project Hail Mary", "due_date": d(-3), "renewals": 0, "returned": False},
        {"id": "LN-1002", "user_id": "P-002", "book_id": "B-003", "title": "Atomic Habits", "due_date": d(5), "renewals": 0, "returned": False},
        {"id": "LN-1003", "user_id": "P-002", "book_id": "B-006", "title": "Dune", "due_date": d(10), "renewals": 2, "returned": False},
    ]
    holds = [{"id": f"H-{1000 + i}", "user_id": "P-003", "book_id": f"B-{i:03d}", "title": titles[i - 1][0],
              "status": "waiting", "placed_on": d(-i)} for i in range(1, 6)]
    info = [{"id": "library", "name": "Maple Street Library", "address": "45 Maple St, Schaumburg, IL",
             "hours": "Mon-Thu 9:00-20:00, Fri-Sat 9:00-17:00, Sun closed",
             "rules": "Loans last 21 days. Up to 2 renewals. Max 5 holds. No renewals for overdue items."}]
    return {"books": books, "loans": loans, "holds": holds, "info": info}


def gym():
    types = [("Morning Yoga", "yoga", "beginner", "Asha", "07:00", 20),
             ("Spin Express", "spin", "intermediate", "Marco", "12:00", 15),
             ("HIIT Blast", "hiit", "advanced", "Kim", "18:00", 12),
             ("Pilates Core", "pilates", "beginner", "Asha", "09:30", 14),
             ("Boxing Basics", "boxing", "beginner", "Ray", "19:00", 10)]
    classes, n = [], 1
    for day in range(0, 7):
        for name, t, lvl, inst, start, cap in random.sample(types, 3):
            h, m = map(int, start.split(":"))
            classes.append({"id": f"C-{n:03d}", "name": name, "type": t, "level": lvl, "instructor": inst,
                            "date": d(day), "start_time": start, "end_time": f"{h + 1:02d}:{m:02d}",
                            "capacity": cap, "premium_only": t == "boxing"})
            n += 1
    members = [{"id": "M-001", "name": "Chris", "plan": "Premium"},
               {"id": "M-002", "name": "Dana", "plan": "Basic"},
               {"id": "M-003", "name": "Eli", "plan": "Basic"}]
    bookings = [{"id": "B-1001", "user_id": "M-001", "class_id": classes[3]["id"], "class_name": classes[3]["name"],
                 "date": classes[3]["date"], "start_time": classes[3]["start_time"], "status": "booked"}]
    info = [{"id": "gym", "name": "PulseFit", "hours": "Mon-Fri 5:30-22:00, Sat-Sun 7:00-20:00",
             "plans": {"Basic": "$29/month, all classes except boxing", "Premium": "$49/month, all classes"},
             "cancellation_policy": "Cancel at least 2 hours before class.", "address": "800 Golf Rd, Schaumburg, IL"}]
    return {"classes": classes, "members": members, "bookings": bookings, "info": info}


def conference():
    speakers = [
        {"id": "S-001", "name": "Dr. Lena Ortiz", "company": "Northwind AI", "bio": "Builds agent platforms."},
        {"id": "S-002", "name": "Raj Mehta", "company": "CloudCraft", "bio": "Serverless architect."},
        {"id": "S-003", "name": "Grace Kim", "company": "DataNest", "bio": "Works on data pipelines."},
        {"id": "S-004", "name": "Omar Haddad", "company": "SecureOps", "bio": "Cloud security lead."},
    ]
    talks = [
        ("Building agents with LangGraph", "AI", "S-001", 0, "09:30", "10:15", "Hall A", ["agents", "langgraph"]),
        ("Serverless at scale", "Cloud", "S-002", 0, "09:30", "10:15", "Room 2", ["lambda", "serverless"]),
        ("RAG that actually works", "AI", "S-001", 0, "11:00", "11:45", "Hall A", ["rag", "llm"]),
        ("DynamoDB data modeling", "Cloud", "S-002", 0, "13:00", "13:45", "Room 2", ["dynamodb"]),
        ("Streaming data pipelines", "Data", "S-003", 0, "14:00", "14:45", "Room 3", ["kafka", "streaming"]),
        ("Securing AI apps", "Security", "S-004", 1, "09:30", "10:15", "Hall A", ["security", "llm"]),
        ("Hands-on: deploy with CloudFormation", "Cloud", "S-002", 1, "11:00", "12:30", "Lab 1", ["workshop", "cfn"]),
        ("Evaluating LLM apps", "AI", "S-003", 1, "13:00", "13:45", "Hall A", ["evaluation", "llm"]),
    ]
    sessions = [{"id": f"SE-{i:03d}", "title": t, "track": tr, "speaker_id": sp,
                 "speaker_name": next(s["name"] for s in speakers if s["id"] == sp),
                 "day": d(7 + day), "start_time": st, "end_time": et, "room": room, "tags": tags,
                 "abstract": f"A practical session on {t.lower()}."}
                for i, (t, tr, sp, day, st, et, room, tags) in enumerate(talks, 1)]
    agendas = [{"id": "A-001", "session_ids": ["SE-001"]}]
    info = [{"id": "venue", "name": "Schaumburg Convention Center", "wifi": "DevSummit-Guest / password at badge desk",
             "food": "Lunch 12:00-13:00 in the Atrium", "parking": "Garage P2, free with badge",
             "rooms": {"Hall A": "Level 1", "Room 2": "Level 2", "Room 3": "Level 2", "Lab 1": "Level 3"}}]
    return {"speakers": speakers, "sessions": sessions, "agendas": agendas, "info": info}


GENERATORS = {"restaurant": restaurant, "library": library, "gym": gym, "conference": conference}

if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "restaurant"
    if name not in GENERATORS:
        sys.exit(f"Unknown scenario '{name}'. Pick one of: {', '.join(GENERATORS)}")
    out = Path(__file__).resolve().parents[1] / "data" / f"{name}.json"
    out.parent.mkdir(exist_ok=True)
    data = GENERATORS[name]()
    out.write_text(json.dumps(data, indent=2))
    print(f"Wrote {out} ({', '.join(f'{k}: {len(v)}' for k, v in data.items())})")
