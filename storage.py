import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DB = os.path.join(BASE_DIR, "catalog.db")


class CatalogStore:
    def __init__(self, db_path=DEFAULT_DB):
        self.db_path = db_path

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def setup_schema(self):
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS book_listings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    book_title TEXT NOT NULL,
                    course_code TEXT NOT NULL,
                    edition TEXT DEFAULT '',
                    book_condition TEXT NOT NULL DEFAULT 'Good',
                    offer_mode TEXT NOT NULL DEFAULT 'Exchange',
                    price_sar REAL DEFAULT 0,
                    student_name TEXT NOT NULL,
                    contact_info TEXT NOT NULL,
                    availability TEXT NOT NULL DEFAULT 'Available',
                    posted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS course_summaries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    topic_title TEXT NOT NULL,
                    course_code TEXT NOT NULL,
                    unit_label TEXT DEFAULT '',
                    content_notes TEXT NOT NULL,
                    contributor TEXT NOT NULL,
                    likes INTEGER NOT NULL DEFAULT 0,
                    posted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS swap_requests (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    listing_id INTEGER,
                    book_title TEXT NOT NULL,
                    requester_name TEXT NOT NULL,
                    requester_contact TEXT NOT NULL,
                    note TEXT DEFAULT '',
                    req_status TEXT NOT NULL DEFAULT 'Pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (listing_id) REFERENCES book_listings (id) ON DELETE SET NULL
                )
            """)
            conn.commit()

    def get_metrics(self):
        with self._connect() as conn:
            avail = conn.execute(
                "SELECT COUNT(*) FROM book_listings WHERE availability = 'Available'"
            ).fetchone()[0]
            notes = conn.execute("SELECT COUNT(*) FROM course_summaries").fetchone()[0]
            pending = conn.execute(
                "SELECT COUNT(*) FROM swap_requests WHERE req_status = 'Pending'"
            ).fetchone()[0]
            return {
                "available_books": avail,
                "total_summaries": notes,
                "pending_requests": pending,
            }

    # --- Book Listings ---
    def list_books(self, search="", offer_mode=""):
        sql = "SELECT * FROM book_listings WHERE 1=1"
        params = []
        if search:
            sql += " AND (LOWER(book_title) LIKE ? OR LOWER(course_code) LIKE ?)"
            like = f"%{search.lower()}%"
            params.extend([like, like])
        if offer_mode:
            sql += " AND offer_mode = ?"
            params.append(offer_mode)
        sql += " ORDER BY id DESC"
        with self._connect() as conn:
            return [dict(r) for r in conn.execute(sql, params).fetchall()]

    def add_book(self, book_title, course_code, edition, book_condition,
                 offer_mode, price_sar, student_name, contact_info):
        with self._connect() as conn:
            conn.execute("""
                INSERT INTO book_listings
                (book_title, course_code, edition, book_condition, offer_mode,
                 price_sar, student_name, contact_info)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (book_title, course_code.upper(), edition, book_condition,
                  offer_mode, price_sar, student_name, contact_info))
            conn.commit()

    def toggle_book_status(self, book_id):
        with self._connect() as conn:
            row = conn.execute(
                "SELECT availability FROM book_listings WHERE id = ?", (book_id,)
            ).fetchone()
            if row:
                nxt = "Exchanged" if row["availability"] == "Available" else "Available"
                conn.execute(
                    "UPDATE book_listings SET availability = ? WHERE id = ?",
                    (nxt, book_id),
                )
                conn.commit()

    def remove_book(self, book_id):
        with self._connect() as conn:
            conn.execute("DELETE FROM book_listings WHERE id = ?", (book_id,))
            conn.commit()

    # --- Course Summaries ---
    def list_summaries(self, search=""):
        sql = "SELECT * FROM course_summaries WHERE 1=1"
        params = []
        if search:
            sql += " AND (LOWER(topic_title) LIKE ? OR LOWER(course_code) LIKE ?)"
            like = f"%{search.lower()}%"
            params.extend([like, like])
        sql += " ORDER BY likes DESC, id DESC"
        with self._connect() as conn:
            return [dict(r) for r in conn.execute(sql, params).fetchall()]

    def add_summary(self, topic_title, course_code, unit_label, content_notes, contributor):
        with self._connect() as conn:
            conn.execute("""
                INSERT INTO course_summaries
                (topic_title, course_code, unit_label, content_notes, contributor)
                VALUES (?, ?, ?, ?, ?)
            """, (topic_title, course_code.upper(), unit_label, content_notes, contributor))
            conn.commit()

    def upvote_summary(self, summary_id):
        with self._connect() as conn:
            conn.execute(
                "UPDATE course_summaries SET likes = likes + 1 WHERE id = ?",
                (summary_id,),
            )
            conn.commit()

    def remove_summary(self, summary_id):
        with self._connect() as conn:
            conn.execute("DELETE FROM course_summaries WHERE id = ?", (summary_id,))
            conn.commit()

    # --- Swap Requests ---
    def list_requests(self):
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM swap_requests ORDER BY id DESC").fetchall()
            return [dict(r) for r in rows]

    def add_request(self, listing_id, book_title, requester_name, requester_contact, note):
        with self._connect() as conn:
            conn.execute("""
                INSERT INTO swap_requests
                (listing_id, book_title, requester_name, requester_contact, note)
                VALUES (?, ?, ?, ?, ?)
            """, (listing_id, book_title, requester_name, requester_contact, note))
            conn.commit()

    def update_request_status(self, req_id, new_status):
        with self._connect() as conn:
            conn.execute(
                "UPDATE swap_requests SET req_status = ? WHERE id = ?",
                (new_status, req_id),
            )
            conn.commit()

    def remove_request(self, req_id):
        with self._connect() as conn:
            conn.execute("DELETE FROM swap_requests WHERE id = ?", (req_id,))
            conn.commit()


if __name__ == "__main__":
    store = CatalogStore()
    store.setup_schema()
    print(f"UniBooks catalog database ready at: {store.db_path}")