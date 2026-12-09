# UniBooks — Campus Textbook & Study Notes Exchange

A lightweight web application built for Umm Al-Qura University (UQU) students to exchange used textbooks, share course summaries, and coordinate campus pickup requests.

## Key Modules
- **Used Textbooks Catalog:** Publish, search, filter by offer type (Exchange / Free / Sell), and toggle availability.
- **Study Notes Library:** Share course summaries by unit/chapter and upvote helpful notes.
- **Exchange Requests Tracker:** Submit book pickup requests and track status (`Pending`, `Approved`, `Completed`).

## Tech Stack
- **Backend:** Python 3, Flask (MVC Architecture)
- **Database:** SQLite3 via OOP `CatalogStore` (`storage.py` / `catalog.db`)
- **Frontend:** Jinja2 Templates & Custom CSS (`static/style.css`)

## How to Run Locally
```bash
pip install -r requirements.txt
python storage.py
python server.py
