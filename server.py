import os
from flask import Flask, flash, redirect, render_template, request, url_for
from storage import CatalogStore

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__, instance_path=os.path.join(BASE_DIR, "instance"))
app.secret_key = "unibooks-campus-exchange-key"

store = CatalogStore()
store.setup_schema()


@app.route("/")
def books_page():
    q = request.args.get("q", "").strip()
    mode = request.args.get("mode", "").strip()
    books = store.list_books(search=q, offer_mode=mode)
    metrics = store.get_metrics()
    return render_template(
        "books.html",
        active_page="books",
        books=books,
        metrics=metrics,
        q=q,
        mode=mode,
    )


@app.route("/books/add", methods=["POST"])
def add_book():
    book_title = request.form.get("book_title", "").strip()
    course_code = request.form.get("course_code", "").strip()
    edition = request.form.get("edition", "").strip()
    book_condition = request.form.get("book_condition", "Good").strip()
    offer_mode = request.form.get("offer_mode", "Exchange").strip()
    student_name = request.form.get("student_name", "").strip()
    contact_info = request.form.get("contact_info", "").strip()
    try:
        price_sar = float(request.form.get("price_sar") or 0)
    except ValueError:
        price_sar = 0.0

    if not (book_title and course_code and student_name and contact_info):
        flash("Please fill in all required textbook fields.", "error")
        return redirect(url_for("books_page"))

    if offer_mode != "Sell":
        price_sar = 0.0

    store.add_book(
        book_title,
        course_code,
        edition,
        book_condition,
        offer_mode,
        price_sar,
        student_name,
        contact_info,
    )
    flash("Textbook listing published successfully.", "success")
    return redirect(url_for("books_page"))


@app.route("/books/<int:book_id>/toggle", methods=["POST"])
def toggle_book(book_id):
    store.toggle_book_status(book_id)
    flash("Textbook availability updated.", "success")
    return redirect(url_for("books_page"))


@app.route("/books/<int:book_id>/delete", methods=["POST"])
def delete_book(book_id):
    store.remove_book(book_id)
    flash("Textbook listing removed.", "success")
    return redirect(url_for("books_page"))


@app.route("/notes")
def notes_page():
    q = request.args.get("q", "").strip()
    summaries = store.list_summaries(search=q)
    metrics = store.get_metrics()
    return render_template(
        "notes.html",
        active_page="notes",
        summaries=summaries,
        metrics=metrics,
        q=q,
    )


@app.route("/notes/add", methods=["POST"])
def add_note():
    topic_title = request.form.get("topic_title", "").strip()
    course_code = request.form.get("course_code", "").strip()
    unit_label = request.form.get("unit_label", "").strip()
    content_notes = request.form.get("content_notes", "").strip()
    contributor = request.form.get("contributor", "").strip()

    if not (topic_title and course_code and content_notes and contributor):
        flash("Please complete all required study note fields.", "error")
        return redirect(url_for("notes_page"))

    store.add_summary(topic_title, course_code, unit_label, content_notes, contributor)
    flash("Study summary published to the library.", "success")
    return redirect(url_for("notes_page"))


@app.route("/notes/<int:summary_id>/like", methods=["POST"])
def like_note(summary_id):
    store.upvote_summary(summary_id)
    return redirect(url_for("notes_page"))


@app.route("/notes/<int:summary_id>/delete", methods=["POST"])
def delete_note(summary_id):
    store.remove_summary(summary_id)
    flash("Study summary deleted.", "success")
    return redirect(url_for("notes_page"))


@app.route("/requests")
def requests_page():
    all_requests = store.list_requests()
    books = store.list_books()
    metrics = store.get_metrics()
    return render_template(
        "requests.html",
        active_page="requests",
        requests_list=all_requests,
        books=books,
        metrics=metrics,
    )


@app.route("/requests/add", methods=["POST"])
def add_request():
    raw_listing = request.form.get("listing_id", "").strip()
    listing_id = int(raw_listing) if raw_listing.isdigit() else None
    book_title = request.form.get("book_title", "").strip()
    requester_name = request.form.get("requester_name", "").strip()
    requester_contact = request.form.get("requester_contact", "").strip()
    note = request.form.get("note", "").strip()

    if listing_id and not book_title:
        for b in store.list_books():
            if b["id"] == listing_id:
                book_title = f"{b['book_title']} ({b['course_code']})"
                break

    if not (book_title and requester_name and requester_contact):
        flash("Please select or enter a textbook and your contact info.", "error")
        return redirect(url_for("requests_page"))

    store.add_request(listing_id, book_title, requester_name, requester_contact, note)
    flash("Exchange request submitted.", "success")
    return redirect(url_for("requests_page"))


@app.route("/requests/<int:req_id>/status", methods=["POST"])
def update_request_status(req_id):
    new_status = request.form.get("req_status", "Pending").strip()
    if new_status in ("Pending", "Approved", "Completed"):
        store.update_request_status(req_id, new_status)
        flash(f"Request status changed to {new_status}.", "success")
    return redirect(url_for("requests_page"))


@app.route("/requests/<int:req_id>/delete", methods=["POST"])
def delete_request(req_id):
    store.remove_request(req_id)
    flash("Exchange request deleted.", "success")
    return redirect(url_for("requests_page"))


if __name__ == "__main__":
    app.run(debug=True, port=5001)