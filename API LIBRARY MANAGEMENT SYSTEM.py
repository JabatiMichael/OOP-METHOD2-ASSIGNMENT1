import asyncio
from typing import List, Dict, Optional
from datetime import datetime, timedelta
# Fake database using lists + dicts
books: List = [
    {"id": 1, "title": "Intro to Python", "author": "A. Coker", "category": "IT", "available": True},
    {"id": 2, "title": "Salone Culture", "author": "M. Sesay", "category": "History", "available": True},
    {"id": 3, "title": "Graphic Design 101", "author": "L. Kamara", "category": "Design", "available": False}
]
borrowed_records: List = []
user_fines: Dict = {}  # {user_id: fine_amount}
async def search_books(title: str = "", author: str = "", category: str = "") -> List:
    """
    Endpoint 1: Search for books by title, author, or category.
    Simulates GET /books
    """
    await asyncio.sleep(0.2)  # Simulate database query delay
    results = books
   
    if title:
        results = [b for b in results if title.lower() in b["title"].lower()]
    if author:
        results = [b for b in results if author.lower() in b["author"].lower()]
    if category:
        results = [b for b in results if category.lower() in b["category"].lower()]
       
    print(f"[SEARCH] Found {len(results)} books")
    return results
async def borrow_book(book_id: int, user_id: int) -> Dict:
    """
    Endpoint 2: Borrow a book if available. Due in 14 days.
    Simulates POST /borrow
    """
    await asyncio.sleep(0.3)  # Simulate processing time
   
    for book in books:
        if book["id"] == book_id:
            if not book["available"]:
                print(f"[BORROW] Failed: Book {book_id} not available")
                return {"status": "error", "message": "Book already borrowed"}
           
            # Mark as borrowed
            book["available"] = False
            due_date = datetime.now() + timedelta(days=14)
            record = {
                "book_id": book_id,
                "user_id": user_id,
                "borrow_date": datetime.now().strftime("%Y-%m-%d"),
                "due_date": due_date.strftime("%Y-%m-%d")
            }
            borrowed_records.append(record)
            print(f"[BORROW] Success: User {user_id} borrowed Book {book_id}")
            return {"status": "success", "record": record}
           
    print(f"[BORROW] Failed: Book {book_id} not found")
    return {"status": "error", "message": "Book not found"}
async def return_book(book_id: int, user_id: int) -> Dict:
    """
    Endpoint 3: Return a book and calculate fines if overdue.
    Fine = Le 1,000 per day late
    """
    await asyncio.sleep(0.2)
   
    for record in borrowed_records:
        if record["book_id"] == book_id and record["user_id"] == user_id:
            due_date = datetime.strptime(record["due_date"], "%Y-%m-%d")
            days_late = (datetime.now() - due_date).days
            fine = max(0, days_late * 1000)  # Le 1000 per day
           
            # Update book + remove record
            for book in books:
                if book["id"] == book_id:
                    book["available"] = True
           
            borrowed_records.remove(record)
            user_fines[user_id] = user_fines.get(user_id, 0) + fine
           
            print(f"[RETURN] User {user_id} returned Book {book_id}. Fine: Le {fine}")
            return {"status": "success", "fine_incurred": fine}
           
    return {"status": "error", "message": "No borrow record found"}
async def main() -> None:
    """
    Simulate multiple users accessing the system at the same time.
    This proves async works for concurrent access.
    """
    print("=== Limkokwing Library API Simulation Start ===\n")
   
    # Run 3 users at the same time using asyncio.gather
    results = await asyncio.gather(
        search_books(title="Python"),
        borrow_book(book_id=1, user_id=101),  # User 101 borrows Python book
        borrow_book(book_id=2, user_id=102),  # User 102 borrows Salone Culture
        borrow_book(book_id=1, user_id=103)   # User 103 tries same book - should fail
    )
   
    print("\n=== Final State ===")
    print(f"Books: {books}")
    print(f"Borrow Records: {borrowed_records}")
if __name__ == "__main__":
    asyncio.run(main()) 