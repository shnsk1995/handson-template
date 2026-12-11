"""Tools for the library scenario."""
from datetime import date, timedelta

from langchain_core.tools import tool

from app import db

MAX_HOLDS = 5
MAX_RENEWALS = 2
LOAN_DAYS = 21


@tool
def search_catalog(query: str) -> list[dict]:
    """Search books by words in the title, author, subject or genre."""
    q = query.lower().split()
    hits = []
    for book in db.list_items("books"):
        text = f"{book['title']} {book['author']} {book.get('genre', '')} {' '.join(book.get('subjects', []))}".lower()
        if all(word in text for word in q):
            hits.append(book)
    return hits[:15]


@tool
def place_hold(user_id: str, book_id: str) -> dict:
    """Place a hold on a book for the patron. Call only after the user confirmed."""
    book = db.get_item("books", book_id)
    if not book:
        return {"error": f"No book {book_id}."}
    holds = [h for h in db.list_items("holds") if h["user_id"] == user_id and h["status"] == "waiting"]
    if len(holds) >= MAX_HOLDS:
        return {"error": f"You already have {MAX_HOLDS} holds, which is the limit."}
    if any(h["book_id"] == book_id for h in holds):
        return {"error": "You already have a hold on this book."}
    hold_id = db.next_id("holds", "H-")
    hold = {"user_id": user_id, "book_id": book_id, "title": book["title"], "status": "waiting",
            "placed_on": date.today().isoformat()}
    db.put_item("holds", hold_id, hold)
    return {"hold_id": hold_id, **hold}


@tool
def my_loans(user_id: str) -> dict:
    """The patron's current loans (with due dates and overdue flag) and waiting holds."""
    today = date.today().isoformat()
    loans = [{**l, "overdue": l["due_date"] < today} for l in db.list_items("loans")
             if l["user_id"] == user_id and not l.get("returned")]
    holds = [h for h in db.list_items("holds") if h["user_id"] == user_id and h["status"] == "waiting"]
    return {"loans": loans, "holds": holds}


@tool
def renew_loan(user_id: str, loan_id: str) -> dict:
    """Renew a loan for another 21 days. Not allowed if overdue, renewed twice already,
    or someone else has a hold on the book. Call only after the user confirmed."""
    loan = db.get_item("loans", loan_id)
    if not loan or loan["user_id"] != user_id or loan.get("returned"):
        return {"error": f"No active loan {loan_id} for this patron."}
    if loan["due_date"] < date.today().isoformat():
        return {"error": "This loan is overdue. Please return it at the desk."}
    if loan.get("renewals", 0) >= MAX_RENEWALS:
        return {"error": "This loan has already been renewed the maximum number of times."}
    if any(h["book_id"] == loan["book_id"] and h["status"] == "waiting" for h in db.list_items("holds")):
        return {"error": "Another patron is waiting for this book, so it cannot be renewed."}
    loan["due_date"] = (date.fromisoformat(loan["due_date"]) + timedelta(days=LOAN_DAYS)).isoformat()
    loan["renewals"] = loan.get("renewals", 0) + 1
    db.put_item("loans", loan_id, loan)
    return loan


@tool
def get_library_info(topic: str = "") -> dict:
    """Library facts: hours, address, loan rules. topic is optional."""
    return db.get_item("info", "library") or {}
