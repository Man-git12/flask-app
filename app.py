"""
Starkids Public School — local website.
One command:  python app.py
Creates SQLite, seeds the gallery, opens the browser.
"""
from __future__ import annotations

import os
import sqlite3
import subprocess
import sys
import threading
import webbrowser
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ON_VERCEL = bool(os.environ.get("VERCEL"))
# Serverless filesystems are read-only except /tmp, so the SQLite file lives there on Vercel.
DB_PATH = Path("/tmp/starkids.db") if ON_VERCEL else ROOT / "starkids.db"
PORT = 5050


def ensure_requirements() -> None:
    if ON_VERCEL:
        return
    try:
        import flask  # noqa: F401
    except ImportError:
        req = ROOT / "requirements.txt"
        print("Installing packages from requirements.txt ...")
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-r", str(req)]
        )


ensure_requirements()

from functools import wraps  # noqa: E402

from flask import (  # noqa: E402
    Flask,
    flash,
    g,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash  # noqa: E402

app = Flask(
    __name__,
    static_folder="static",
    template_folder="templates",
)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "starkids-local-site")
app.config["TEMPLATES_AUTO_RELOAD"] = True


@app.context_processor
def inject_user():
    uid = session.get("user_id")
    user = None
    if uid:
        user = get_db().execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()
    return {"me": user}


GALLERY_SEED = [
    (
        "Our campus, Vishwanath Colony",
        "The Star Kids Public School building in Shambunipet, Warangal — a compact, well-kept campus families know by the red signboard.",
        "campus-all.jpg",
    ),
    (
        "Main block and school sign",
        "English-medium classes are held in this block. The board greets every child at the gate: Nursery through the primary years.",
        "campus-building.jpg",
    ),
    (
        "Campus frontage",
        "Ground-floor rooms open onto the street, so drop-off is simple and the office is easy to find.",
        "campus-entrance.jpg",
    ),
    (
        "Ready to learn",
        "Abacus, numbers and a curious mind — the spirit of a Star Kids morning.",
        "hero-student.jpg",
    ),
    (
        "Assembly and national days",
        "Flag hoisting, songs and a shared sense of belonging on the school grounds.",
        "event-assembly.jpg",
    ),
    (
        "Yoga and cultural hour",
        "Girls present a yoga sequence in white and saffron — body, breath and confidence together.",
        "yoga-performance.jpg",
    ),
    (
        "Certificate morning",
        "Teachers and guests honour effort. Every child is seen, not only the toppers.",
        "certificate-day.jpg",
    ),
    (
        "Our learners in uniform",
        "A class lines up in the school courtyard — small groups, so teachers can know each child by name.",
        "class-photo.jpg",
    ),
    (
        "Friendship on campus",
        "Star Kids is a neighbourhood school. Children arrive as classmates and leave as a little community.",
        "students-group.jpg",
    ),
    (
        "A moment of pride",
        "Families join us for prize days and festivals. Parents are partners, not visitors.",
        "award-ceremony.jpg",
    ),
    (
        "Admissions 2026–27",
        "The school’s admission notice for the new academic year. Walk in, call, or send an enquiry from this website.",
        "admission-flyer.jpg",
    ),
    (
        "Story circle",
        "Audio-visual and spoken English sit beside Telugu. Children hear stories, then tell their own.",
        "teacher-students.jpg",
    ),
    (
        "Classroom work",
        "Drawing, writing and group tables — lessons designed for Nursery through Fifth, not copied from high school.",
        "classroom.jpg",
    ),
    (
        "Smart-class lessons",
        "Projectors and planned slides support the blackboard, so abstract ideas become pictures.",
        "kids-learning.jpg",
    ),
    (
        "Colour and craft",
        "Art is part of the week, not a rare holiday activity.",
        "art-class.jpg",
    ),
    (
        "Reading corner",
        "Phonics in the early classes, chapter books by Class 5 — a library habit starts small.",
        "reading-corner.jpg",
    ),
    (
        "Hands-on science",
        "Beakers and questions: we introduce science as looking closely, not memorising definitions.",
        "science-fun.jpg",
    ),
    (
        "Yoga and balance",
        "A short wellness practice keeps the school day calm and the body ready to sit and learn.",
        "kids-writing.jpg",
    ),
    (
        "A joyful outing",
        "Transport is available for families who need it. We also plan simple local visits so learning leaves the classroom.",
        "school-bus.jpg",
    ),
    (
        "Play after lessons",
        "A primary school must have room to run. Break time is part of the education.",
        "playground.jpg",
    ),
]


CLASS_LEVELS = [
    {
        "name": "Nursery",
        "slug": "nursery",
        "ages": "Around 3–4 years",
        "focus": "Play, talk and trust. Children learn the rhythm of school before they sit for long lessons.",
        "points": [
            "Rhymes, circle time and spoken English greetings",
            "Telugu songs and the sounds of home",
            "Free play, blocks, clay and outdoor time",
            "Toilet independence, sharing and a calm goodbye at the gate",
        ],
        "image": "welcome-kids.jpg",
    },
    {
        "name": "First Class",
        "slug": "first",
        "ages": "Around 6 years",
        "focus": "Letters that become words, numbers that become meaning, and the first gentle habits of school.",
        "points": [
            "English phonics and spoken lines for everyday school life",
            "Telugu as a living language, not only a textbook",
            "Number sense, shapes and an introduction to the abacus",
            "Drawing, rhymes, yoga and learning to share a classroom",
        ],
        "image": "hero-student.jpg",
    },
    {
        "name": "Second Class",
        "slug": "second",
        "ages": "Around 7 years",
        "focus": "Reading takes off. Children start writing their own sentences and noticing the world around Warangal.",
        "points": [
            "Guided reading and neat handwriting",
            "Addition and subtraction with objects, then on paper",
            "EVS walks: plants, family, neighbourhood and festivals",
            "Story hour and picture talk in English and Telugu",
        ],
        "image": "reading-corner.jpg",
    },
    {
        "name": "Third Class",
        "slug": "third",
        "ages": "Around 8 years",
        "focus": "Independent work begins. Vedic Maths shortcuts sit beside careful written methods.",
        "points": [
            "Paragraph writing and dictation",
            "Multiplication tables with Vedic Maths support",
            "Science as observation: water, air, magnets, the body",
            "Class duties, assembly turns and small projects",
        ],
        "image": "kids-learning.jpg",
    },
    {
        "name": "Fourth Class",
        "slug": "fourth",
        "ages": "Around 9 years",
        "focus": "Longer texts, maps of Telangana, and the confidence to speak in front of the class.",
        "points": [
            "Comprehension, grammar and a class library card",
            "Fractions, measurement and abacus speed drills",
            "Social studies of our state and the idea of India",
            "Art, yoga and inter-house games",
        ],
        "image": "classroom.jpg",
    },
    {
        "name": "Fifth Class",
        "slug": "fifth",
        "ages": "Around 10 years",
        "focus": "The last primary year: we send children on ready for upper primary, not anxious about it.",
        "points": [
            "Essay writing, debate and English conversation",
            "Decimals, area and word problems",
            "Introductory lab work and computer familiarity",
            "Leadership of younger classes and a year-end exhibition",
        ],
        "image": "teacher-students.jpg",
    },
]
CLASS_NAMES = [c["name"] for c in CLASS_LEVELS]
CLASS_BY_SLUG = {c["slug"]: c for c in CLASS_LEVELS}


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_exc=None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    first = not DB_PATH.exists()
    db = sqlite3.connect(DB_PATH)
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS gallery (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            image TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS enquiries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            parent_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            child_name TEXT,
            class_applying TEXT,
            message TEXT,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL,
            class_name TEXT
        );
        CREATE TABLE IF NOT EXISTS teacher_classes (
            user_id INTEGER NOT NULL,
            class_name TEXT NOT NULL,
            UNIQUE(user_id, class_name)
        );
        CREATE TABLE IF NOT EXISTS assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            class_name TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            due_date TEXT,
            created_by INTEGER NOT NULL,
            created_at TEXT NOT NULL
        );
        """
    )
    count = db.execute("SELECT COUNT(*) FROM gallery").fetchone()[0]
    if count == 0:
        db.executemany(
            "INSERT INTO gallery (title, description, image) VALUES (?, ?, ?)",
            GALLERY_SEED,
        )
        print(f"Seeded gallery with {len(GALLERY_SEED)} photographs.")
    users = db.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if users == 0:
        admin_id = db.execute(
            "INSERT INTO users (name, username, password_hash, role, class_name) VALUES (?, ?, ?, ?, ?)",
            (
                "Office Admin",
                "admin",
                generate_password_hash("admin123"),
                "admin",
                None,
            ),
        ).lastrowid
        teacher_id = db.execute(
            "INSERT INTO users (name, username, password_hash, role, class_name) VALUES (?, ?, ?, ?, ?)",
            (
                "Class Teacher",
                "teacher",
                generate_password_hash("teacher123"),
                "teacher",
                None,
            ),
        ).lastrowid
        db.execute(
            "INSERT INTO users (name, username, password_hash, role, class_name) VALUES (?, ?, ?, ?, ?)",
            (
                "Aarav Kumar",
                "student",
                generate_password_hash("student123"),
                "student",
                "First Class",
            ),
        )
        for klass in CLASS_NAMES:
            db.execute(
                "INSERT INTO teacher_classes (user_id, class_name) VALUES (?, ?)",
                (teacher_id, klass),
            )
        db.execute(
            """
            INSERT INTO assignments (class_name, title, description, due_date, created_by, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                "First Class",
                "Practice A, B, C in the four-line book",
                "Write each letter twice, once in pencil and once in crayon. Bring the book on Monday.",
                "2026-12-20",
                teacher_id,
                datetime.now().isoformat(timespec="seconds"),
            ),
        )
        print("Seeded dashboard users: admin / admin123, teacher / teacher123, student / student123")
        _ = admin_id
    db.commit()
    if first:
        pass
    db.close()


@app.before_request
def ensure_db_ready() -> None:
    if not app.config.get("_DB_READY"):
        init_db()
        app.config["_DB_READY"] = True


SCHOOL = {
    "name": "Starkids Public School",
    "short": "Star Kids",
    "since": 2009,
    "tagline": "Your child's bright future is our work.",
    "tagline_te": "మీ పిల్లల ఉజ్వల విద్యకు అర్పణం",
    "medium": "English medium",
    "recognition": "Recognised by the Government of Telangana",
    "address_line": "19-11-328, Vishwanath Colony, opposite Nagamaiah Temple Arch",
    "locality": "Shambunipet, Warangal, Telangana 506005",
    "hours": "Monday to Saturday, 9:00 AM – 4:00 PM",
    "phones": ["9848906224", "9059751233"],
    "email": "admissions@starkidspublicschool.in",
    "map_query": "Star Kids Public School Vishwanath Colony Shambunipet Warangal",
    "classes": CLASS_LEVELS,
    "leaders": [
        {
            "name": "M. S. Ramachary",
            "role": "Founder & President",
            "qual": "B.Com., B.Ed. · Retired Gazetted Headmaster",
            "phone": "9848471207",
            "photo": "founder.jpg",
        },
        {
            "name": "Dr. P. Shrujana",
            "role": "Director",
            "qual": "M.Sc., Ph.D., B.Ed.",
            "phone": "9948279177",
            "photo": "director.jpg",
        },
        {
            "name": "M. Sridhar",
            "role": "Secretary & Correspondent",
            "qual": "M.A. (M.Phil.)",
            "phone": "9848906224",
            "photo": "secretary.jpg",
        },
    ],
}


def current_user():
    uid = session.get("user_id")
    if not uid:
        return None
    return get_db().execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not current_user():
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


def teacher_classes_for(user) -> list[str]:
    if user["role"] == "admin":
        return list(CLASS_NAMES)
    if user["role"] == "student":
        return [user["class_name"]] if user["class_name"] else []
    rows = get_db().execute(
        "SELECT class_name FROM teacher_classes WHERE user_id = ? ORDER BY class_name",
        (user["id"],),
    ).fetchall()
    return [r["class_name"] for r in rows]


def can_post(user, class_name: str) -> bool:
    if user["role"] == "admin":
        return class_name in CLASS_NAMES
    if user["role"] == "teacher":
        return class_name in teacher_classes_for(user)
    return False


@app.route("/")
def home():
    db = get_db()
    gallery = db.execute(
        "SELECT id, title, description, image FROM gallery ORDER BY id"
    ).fetchall()
    return render_template("index.html", school=SCHOOL, gallery=gallery)


@app.route("/api/enquiry", methods=["POST"])
def enquiry():
    data = request.get_json(silent=True) or request.form
    parent = (data.get("parent_name") or "").strip()
    phone = (data.get("phone") or "").strip()
    child = (data.get("child_name") or "").strip()
    klass = (data.get("class_applying") or "").strip()
    message = (data.get("message") or "").strip()
    if len(parent) < 2 or len(phone) < 10:
        return jsonify(ok=False, error="Please share your name and a 10-digit mobile number."), 400
    db = get_db()
    db.execute(
        """
        INSERT INTO enquiries (parent_name, phone, child_name, class_applying, message, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (parent, phone, child, klass, message, datetime.now().isoformat(timespec="seconds")),
    )
    db.commit()
    return jsonify(
        ok=True,
        message="Thank you. The office will call you on a working day. You may also ring 98489 06224.",
    )


@app.route("/health")
def health():
    return {"ok": True, "school": SCHOOL["name"]}


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user():
        return redirect(url_for("dashboard"))
    error = None
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""
        user = get_db().execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            dest = request.args.get("next") or url_for("dashboard")
            if not dest.startswith("/"):
                dest = url_for("dashboard")
            return redirect(dest)
        error = "That username or password is not right. Try admin / admin123."
    return render_template("login.html", school=SCHOOL, error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/dashboard")
@login_required
def dashboard():
    user = current_user()
    allowed = teacher_classes_for(user)
    db = get_db()
    cards = []
    for level in CLASS_LEVELS:
        if user["role"] == "student" and level["name"] not in allowed:
            continue
        if user["role"] == "teacher" and level["name"] not in allowed:
            continue
        n = db.execute(
            "SELECT COUNT(*) FROM assignments WHERE class_name = ?",
            (level["name"],),
        ).fetchone()[0]
        cards.append({**level, "assignment_count": n})
    return render_template(
        "dashboard.html", school=SCHOOL, user=user, cards=cards, classes=CLASS_LEVELS
    )


@app.route("/dashboard/class/<slug>", methods=["GET", "POST"])
@login_required
def class_board(slug):
    level = CLASS_BY_SLUG.get(slug)
    if not level:
        return redirect(url_for("dashboard"))
    user = current_user()
    allowed = teacher_classes_for(user)
    if level["name"] not in allowed and user["role"] != "admin":
        flash("You do not have this class on your dashboard.")
        return redirect(url_for("dashboard"))
    db = get_db()
    if request.method == "POST":
        if not can_post(user, level["name"]):
            flash("Only the class teacher or the office can post work.")
            return redirect(url_for("class_board", slug=slug))
        title = (request.form.get("title") or "").strip()
        description = (request.form.get("description") or "").strip()
        due = (request.form.get("due_date") or "").strip()
        if len(title) < 3 or len(description) < 3:
            flash("Please add a title and a short description.")
        else:
            db.execute(
                """
                INSERT INTO assignments (class_name, title, description, due_date, created_by, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    level["name"],
                    title,
                    description,
                    due or None,
                    user["id"],
                    datetime.now().isoformat(timespec="seconds"),
                ),
            )
            db.commit()
            flash("Assignment posted for the class.")
            return redirect(url_for("class_board", slug=slug))
    work = db.execute(
        """
        SELECT a.*, u.name AS teacher_name
        FROM assignments a
        JOIN users u ON u.id = a.created_by
        WHERE a.class_name = ?
        ORDER BY a.id DESC
        """,
        (level["name"],),
    ).fetchall()
    return render_template(
        "class_board.html",
        school=SCHOOL,
        user=user,
        level=level,
        work=work,
        can_post=can_post(user, level["name"]),
    )


@app.route("/dashboard/assignment/<int:aid>/delete", methods=["POST"])
@login_required
def delete_assignment(aid):
    user = current_user()
    db = get_db()
    row = db.execute("SELECT * FROM assignments WHERE id = ?", (aid,)).fetchone()
    if not row:
        return redirect(url_for("dashboard"))
    if user["role"] != "admin" and row["created_by"] != user["id"]:
        flash("You can only remove work you posted.")
        for level in CLASS_LEVELS:
            if level["name"] == row["class_name"]:
                return redirect(url_for("class_board", slug=level["slug"]))
        return redirect(url_for("dashboard"))
    db.execute("DELETE FROM assignments WHERE id = ?", (aid,))
    db.commit()
    flash("Assignment removed.")
    for level in CLASS_LEVELS:
        if level["name"] == row["class_name"]:
            return redirect(url_for("class_board", slug=level["slug"]))
    return redirect(url_for("dashboard"))


@app.route("/dashboard/people", methods=["GET", "POST"])
@login_required
def people():
    user = current_user()
    if user["role"] != "admin":
        flash("Only the office admin can add teachers and students.")
        return redirect(url_for("dashboard"))
    db = get_db()
    if request.method == "POST":
        action = request.form.get("action") or "create"
        if action == "create":
            name = (request.form.get("name") or "").strip()
            username = (request.form.get("username") or "").strip().lower()
            password = request.form.get("password") or ""
            role = request.form.get("role") or "student"
            class_name = request.form.get("class_name") or None
            if role not in ("admin", "teacher", "student"):
                flash("Choose a valid role.")
            elif len(name) < 2 or len(username) < 3 or len(password) < 4:
                flash("Name, a username of 3+ letters, and a password of 4+ characters are required.")
            else:
                if role == "student" and class_name not in CLASS_NAMES:
                    flash("Pick a class for the student.")
                else:
                    try:
                        uid = db.execute(
                            """
                            INSERT INTO users (name, username, password_hash, role, class_name)
                            VALUES (?, ?, ?, ?, ?)
                            """,
                            (
                                name,
                                username,
                                generate_password_hash(password),
                                role,
                                class_name if role == "student" else None,
                            ),
                        ).lastrowid
                        if role == "teacher":
                            for klass in request.form.getlist("teacher_classes"):
                                if klass in CLASS_NAMES:
                                    db.execute(
                                        "INSERT OR IGNORE INTO teacher_classes (user_id, class_name) VALUES (?, ?)",
                                        (uid, klass),
                                    )
                        db.commit()
                        flash(f"Saved {name} as {role}. They can log in with the username {username}.")
                    except sqlite3.IntegrityError:
                        flash("That username is already used.")
        elif action == "assign":
            tid = int(request.form.get("teacher_id") or 0)
            db.execute("DELETE FROM teacher_classes WHERE user_id = ?", (tid,))
            for klass in request.form.getlist("teacher_classes"):
                if klass in CLASS_NAMES:
                    db.execute(
                        "INSERT OR IGNORE INTO teacher_classes (user_id, class_name) VALUES (?, ?)",
                        (tid, klass),
                    )
            db.commit()
            flash("Updated the classes this teacher can post to.")
    people_rows = db.execute(
        "SELECT * FROM users ORDER BY role, name"
    ).fetchall()
    teacher_map = {}
    for row in db.execute("SELECT user_id, class_name FROM teacher_classes").fetchall():
        teacher_map.setdefault(row["user_id"], []).append(row["class_name"])
    return render_template(
        "people.html",
        school=SCHOOL,
        user=user,
        people=people_rows,
        teacher_map=teacher_map,
        class_names=CLASS_NAMES,
    )


def open_browser() -> None:
    webbrowser.open(f"http://127.0.0.1:{PORT}/")


if __name__ == "__main__":
    os.chdir(ROOT)
    init_db()
    print(f"\nStarkids Public School is opening at http://127.0.0.1:{PORT}/\n")
    threading.Timer(1.2, open_browser).start()
    app.run(host="127.0.0.1", port=PORT, debug=False, use_reloader=False)
