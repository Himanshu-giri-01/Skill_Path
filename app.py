import json
import os
import sqlite3
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta
from functools import wraps

from flask import (
    Flask,
    abort,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "database.db")

XP_PER_SKILL = 100
LEVELS = [
    (1, 0),
    (2, 200),
    (3, 500),
    (4, 900),
    (5, 1400),
    (6, 2000),
    (7, 2700),
]

CAREER_BLUEPRINTS = {
    "Red Teamer": [
        ("Linux", "Master command-line workflows, file permissions, SSH, and Bash automation.", "2 weeks", ["Commands", "Permissions", "SSH", "Bash"], ["Linux Journey", "OverTheWire Bandit"]),
        ("Networking", "Build fluency with TCP/IP, DNS, routing, ports, and traffic inspection.", "2 weeks", ["TCP/IP", "DNS", "Nmap", "Wireshark"], ["Practical Networking", "Wireshark Labs"]),
        ("Python", "Write scripts for enumeration, parsing, automation, and custom tooling.", "3 weeks", ["Scripting", "Requests", "Parsing", "CLI tools"], ["Automate the Boring Stuff", "Python Security Tools"]),
        ("Web Security", "Understand HTTP, auth flaws, injection, XSS, SSRF, and secure testing.", "4 weeks", ["HTTP", "OWASP Top 10", "Burp Suite", "Reporting"], ["PortSwigger Academy", "OWASP WSTG"]),
        ("Active Directory", "Learn Windows domains, Kerberos, lateral movement paths, and hardening signals.", "4 weeks", ["Kerberos", "LDAP", "BloodHound", "Privilege paths"], ["HackTricks AD", "TryHackMe AD rooms"]),
        ("CTFs", "Practice safe, legal exploitation in labs and convert notes into repeatable methods.", "4 weeks", ["Enumeration", "Exploitation", "Privilege escalation", "Writeups"], ["Hack The Box", "TryHackMe"]),
        ("Penetration Testing", "Run scoped assessments from planning to evidence, remediation, and executive reporting.", "5 weeks", ["Scoping", "Testing", "Evidence", "Reports"], ["PTES", "Red Team Field Manual"]),
    ],
    "Blue Teamer": [
        ("Security Foundations", "Learn core threats, controls, risk, and defensive operating models.", "2 weeks", ["CIA triad", "Threats", "Controls", "Risk"], ["NIST CSF", "Security Blue Team"]),
        ("Networking Defense", "Read network flows, baselines, firewalls, and packet evidence.", "3 weeks", ["Flows", "Firewalls", "IDS", "PCAPs"], ["Zeek Docs", "Wireshark Labs"]),
        ("Linux & Windows Logs", "Collect and interpret host telemetry across major operating systems.", "3 weeks", ["Syslog", "Event Viewer", "Auditd", "PowerShell logs"], ["Microsoft Learn", "Elastic Security Labs"]),
        ("SIEM Operations", "Build detections, dashboards, triage queues, and escalation habits.", "4 weeks", ["Queries", "Dashboards", "Alert tuning", "Triage"], ["Splunk Fundamentals", "Sigma HQ"]),
        ("Incident Response", "Handle incidents with containment, eradication, recovery, and lessons learned.", "4 weeks", ["Playbooks", "Containment", "Forensics", "Timeline"], ["NIST 800-61", "DFIR Report"]),
        ("Threat Hunting", "Form hypotheses and hunt for abnormal behavior with repeatable analytics.", "4 weeks", ["Hypotheses", "MITRE ATT&CK", "Baselines", "Hunts"], ["MITRE ATT&CK", "Huntress Labs"]),
    ],
    "Web Developer": [
        ("HTML & Semantics", "Create accessible page structure and forms that work for real users.", "1 week", ["HTML5", "Forms", "SEO basics", "Accessibility"], ["MDN HTML", "web.dev"]),
        ("CSS Systems", "Design responsive layouts, components, and polished interaction states.", "3 weeks", ["Flexbox", "Grid", "Responsive UI", "Design tokens"], ["MDN CSS", "CSS Tricks"]),
        ("JavaScript Basics", "Add interactivity with DOM events, data flow, and browser APIs.", "3 weeks", ["DOM", "Events", "Fetch", "Modules"], ["JavaScript.info", "MDN JS"]),
        ("Backend Basics", "Build server-rendered pages, APIs, sessions, and secure forms.", "3 weeks", ["HTTP", "Routing", "Templates", "Auth"], ["Flask Docs", "Django Girls"]),
        ("Databases", "Model data, query safely, and understand migrations and relationships.", "2 weeks", ["SQL", "Indexes", "Relations", "Migrations"], ["SQLite Docs", "PostgreSQL Tutorial"]),
        ("Deployment", "Ship a production app with environment variables, logs, and monitoring.", "2 weeks", ["Hosting", "Env vars", "Logs", "Monitoring"], ["Render Docs", "Fly.io Docs"]),
    ],
    "Python Developer": [
        ("Python Core", "Understand syntax, data structures, functions, errors, and files.", "3 weeks", ["Data types", "Functions", "Exceptions", "Files"], ["Python Docs", "Real Python"]),
        ("Object-Oriented Design", "Model behavior cleanly with classes, dataclasses, and composition.", "2 weeks", ["Classes", "Dataclasses", "Composition", "Protocols"], ["Python Docs", "Fluent Python excerpts"]),
        ("Automation", "Write practical scripts for files, APIs, scraping, and scheduled work.", "3 weeks", ["CLI", "Requests", "Parsing", "Scheduling"], ["Automate the Boring Stuff", "Typer Docs"]),
        ("Web Apps", "Build Flask or FastAPI services with templates, APIs, and auth.", "4 weeks", ["Flask", "FastAPI", "Auth", "Validation"], ["Flask Docs", "FastAPI Docs"]),
        ("Testing", "Use pytest, fixtures, coverage, and testable architecture.", "2 weeks", ["Pytest", "Fixtures", "Mocking", "Coverage"], ["pytest Docs", "TestDriven.io"]),
        ("Production", "Package, deploy, monitor, and debug Python applications.", "3 weeks", ["Packaging", "Docker", "Logging", "Observability"], ["Packaging Guide", "Docker Docs"]),
    ],
    "AI Engineer": [
        ("Python & Math", "Build the programming and math base for practical model work.", "4 weeks", ["Python", "Linear algebra", "Probability", "NumPy"], ["Khan Academy", "NumPy Docs"]),
        ("Data Handling", "Clean, explore, and transform datasets with reliable pipelines.", "3 weeks", ["Pandas", "EDA", "Cleaning", "Feature prep"], ["Pandas Docs", "Kaggle Learn"]),
        ("Machine Learning", "Train, evaluate, and improve classical ML models.", "5 weeks", ["Regression", "Classification", "Metrics", "Validation"], ["scikit-learn Docs", "Hands-On ML"]),
        ("Deep Learning", "Understand neural nets, optimization, computer vision, and sequence models.", "5 weeks", ["PyTorch", "CNNs", "Transformers", "Training loops"], ["PyTorch Tutorials", "fast.ai"]),
        ("LLM Applications", "Build prompt, retrieval, tool-use, and evaluation workflows.", "4 weeks", ["Prompting", "RAG", "Agents", "Evals"], ["OpenAI Cookbook", "LangChain Docs"]),
        ("MLOps", "Deploy, monitor, version, and maintain models in production.", "4 weeks", ["Model serving", "Monitoring", "Pipelines", "Drift"], ["MLflow Docs", "Evidently AI"]),
    ],
    "Data Analyst": [
        ("Spreadsheet Fluency", "Analyze business data with formulas, pivots, and clear summaries.", "2 weeks", ["Formulas", "Pivots", "Cleaning", "Charts"], ["ExcelJet", "Google Sheets Help"]),
        ("SQL", "Query relational data with joins, grouping, windows, and clean logic.", "4 weeks", ["Selects", "Joins", "Aggregations", "Windows"], ["Mode SQL", "SQLite Tutorial"]),
        ("Python for Analysis", "Use pandas and notebooks to clean, analyze, and automate reports.", "4 weeks", ["Pandas", "Notebooks", "Visualization", "Automation"], ["Kaggle Learn", "Pandas Docs"]),
        ("Statistics", "Apply descriptive stats, uncertainty, experiments, and decision thinking.", "3 weeks", ["Distributions", "Confidence", "A/B tests", "Correlation"], ["OpenIntro", "Khan Academy"]),
        ("Dashboards", "Design dashboards that answer operational questions quickly.", "3 weeks", ["BI design", "Metrics", "Filters", "Storytelling"], ["Tableau Learn", "Power BI Learn"]),
        ("Portfolio", "Ship case studies with clean data, reasoning, visuals, and recommendations.", "2 weeks", ["Case studies", "Narrative", "GitHub", "Presentation"], ["Kaggle Datasets", "Storytelling with Data"]),
    ],
    "UI/UX Designer": [
        ("Design Foundations", "Learn hierarchy, spacing, color, typography, and usability basics.", "3 weeks", ["Hierarchy", "Typography", "Color", "Layout"], ["Laws of UX", "Material Design"]),
        ("Research", "Discover user needs through interviews, surveys, and competitive scans.", "3 weeks", ["Interviews", "Personas", "Journey maps", "Synthesis"], ["Nielsen Norman Group", "IDEO Design Kit"]),
        ("Wireframing", "Turn fuzzy ideas into flows, low-fi screens, and quick prototypes.", "2 weeks", ["Flows", "Wireframes", "User stories", "IA"], ["Figma Learn", "Balsamiq Guide"]),
        ("Visual Systems", "Create polished interfaces with components and design tokens.", "4 weeks", ["Components", "Tokens", "States", "Responsive design"], ["Figma Learn", "Design Systems Repo"]),
        ("Prototyping & Testing", "Validate interaction patterns with clickable prototypes and user tests.", "3 weeks", ["Prototypes", "Usability tests", "Feedback", "Iteration"], ["Maze Guides", "NN/g Testing"]),
        ("Portfolio", "Present problems, process, decisions, and measurable product outcomes.", "3 weeks", ["Case studies", "Story", "Mockups", "Reflection"], ["Bestfolios", "UX Collective"]),
    ],
    "Android Developer": [
        ("Kotlin Core", "Write modern Kotlin with null safety, collections, coroutines, and testing.", "4 weeks", ["Syntax", "Null safety", "Coroutines", "Testing"], ["Kotlin Docs", "Android Basics"]),
        ("Android Fundamentals", "Build screens, navigation, lifecycle-aware components, and resources.", "4 weeks", ["Activities", "Lifecycle", "Navigation", "Resources"], ["Android Developers", "Compose Pathway"]),
        ("Jetpack Compose", "Create responsive, modern UI with state and reusable components.", "4 weeks", ["Composable UI", "State", "Layouts", "Material 3"], ["Compose Docs", "Now in Android"]),
        ("Data & APIs", "Use REST APIs, local storage, repositories, and offline-first patterns.", "4 weeks", ["Retrofit", "Room", "Repositories", "Caching"], ["Android Data Layer", "Retrofit Docs"]),
        ("Quality", "Test UI, business logic, performance, accessibility, and release readiness.", "3 weeks", ["Unit tests", "UI tests", "Profiling", "Accessibility"], ["Android Testing", "Play Console Help"]),
        ("Publishing", "Prepare signing, store assets, analytics, crash reporting, and rollout.", "2 weeks", ["Signing", "Play Store", "Analytics", "Crash reports"], ["Play Console Docs", "Firebase Docs"]),
    ],
}


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SKILLPATH_SECRET", "dev-skillpath-secret-change-me")
    app.config["DATABASE"] = DATABASE

    @app.before_request
    def before_request():
        g.db = get_db()
        g.user = current_user()
        if g.user:
            touch_activity(g.user)

    @app.teardown_appcontext
    def close_db(_error):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.context_processor
    def inject_globals():
        return {
            "theme": session.get("theme", "dark"),
            "today_year": datetime.now().year,
        }

    @app.route("/")
    def index():
        careers = g.db.execute("SELECT * FROM careers ORDER BY generated ASC, career_name ASC LIMIT 8").fetchall()
        return render_template("index.html", careers=careers)

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            if not username or not email or len(password) < 6:
                flash("Use a username, email, and a password with at least 6 characters.", "error")
                return render_template("register.html")
            try:
                cursor = g.db.execute(
                    """
                    INSERT INTO users (username, email, password, level, xp, selected_career_id, streak_days, last_active)
                    VALUES (?, ?, ?, 1, 0, NULL, 1, ?)
                    """,
                    (username, email, generate_password_hash(password), date.today().isoformat()),
                )
                g.db.commit()
            except sqlite3.IntegrityError:
                flash("That username or email is already registered.", "error")
                return render_template("register.html")
            session.clear()
            session["user_id"] = cursor.lastrowid
            flash("Welcome to SkillPath. Choose your first career goal.", "success")
            return redirect(url_for("careers"))
        return render_template("register.html")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            identifier = request.form.get("identifier", "").strip().lower()
            password = request.form.get("password", "")
            user = g.db.execute(
                "SELECT * FROM users WHERE lower(username) = ? OR lower(email) = ?",
                (identifier, identifier),
            ).fetchone()
            if not user or not check_password_hash(user["password"], password):
                flash("Invalid login details.", "error")
                return render_template("login.html")
            session.clear()
            session["user_id"] = user["id"]
            flash("You are back in.", "success")
            return redirect(url_for("dashboard"))
        return render_template("login.html")

    @app.route("/logout")
    def logout():
        session.clear()
        flash("Logged out successfully.", "success")
        return redirect(url_for("index"))

    @app.route("/theme/<mode>")
    def set_theme(mode):
        if mode not in {"dark", "light"}:
            abort(404)
        session["theme"] = mode
        return redirect(request.referrer or url_for("index"))

    @app.route("/dashboard")
    @login_required
    def dashboard():
        stats = user_stats(g.user["id"])
        selected_career = None
        if g.user["selected_career_id"]:
            selected_career = g.db.execute("SELECT * FROM careers WHERE id = ?", (g.user["selected_career_id"],)).fetchone()
        achievements = get_achievements(g.user["id"], stats)
        chart_points = progress_chart(g.user["id"])
        return render_template(
            "dashboard.html",
            stats=stats,
            selected_career=selected_career,
            achievements=achievements,
            chart_points=chart_points,
        )

    @app.route("/careers", methods=["GET", "POST"])
    @login_required
    def careers():
        if request.method == "POST":
            career_name = request.form.get("career_name", "").strip()
            if not career_name:
                flash("Tell SkillPath what career goal you want.", "error")
                return redirect(url_for("careers"))
            career_id = ensure_career(career_name, generated=True)
            g.db.execute("UPDATE users SET selected_career_id = ? WHERE id = ?", (career_id, g.user["id"]))
            g.db.commit()
            flash(f"Generated your {career_name} roadmap.", "success")
            return redirect(url_for("roadmap", career_id=career_id))

        careers_rows = g.db.execute(
            """
            SELECT c.*,
                COUNT(s.id) AS skill_count,
                COALESCE(SUM(CASE WHEN up.completed = 1 AND up.user_id = ? THEN 1 ELSE 0 END), 0) AS completed_count
            FROM careers c
            LEFT JOIN skills s ON s.career_id = c.id
            LEFT JOIN user_progress up ON up.skill_id = s.id AND up.user_id = ?
            GROUP BY c.id
            ORDER BY c.generated ASC, c.career_name ASC
            """,
            (g.user["id"], g.user["id"]),
        ).fetchall()
        return render_template("careers.html", careers=careers_rows)

    @app.route("/select-career/<int:career_id>", methods=["POST"])
    @login_required
    def select_career(career_id):
        career = g.db.execute("SELECT * FROM careers WHERE id = ?", (career_id,)).fetchone()
        if not career:
            abort(404)
        g.db.execute("UPDATE users SET selected_career_id = ? WHERE id = ?", (career_id, g.user["id"]))
        g.db.commit()
        flash(f"{career['career_name']} is now your active goal.", "success")
        return redirect(url_for("roadmap", career_id=career_id))

    @app.route("/roadmap")
    @login_required
    def current_roadmap():
        if not g.user["selected_career_id"]:
            return redirect(url_for("careers"))
        return redirect(url_for("roadmap", career_id=g.user["selected_career_id"]))

    @app.route("/roadmap/<int:career_id>")
    @login_required
    def roadmap(career_id):
        career = g.db.execute("SELECT * FROM careers WHERE id = ?", (career_id,)).fetchone()
        if not career:
            abort(404)
        ensure_progress_rows(g.user["id"], career_id)
        skills = g.db.execute(
            """
            SELECT s.*, COALESCE(up.completed, 0) AS completed
            FROM skills s
            LEFT JOIN user_progress up ON up.skill_id = s.id AND up.user_id = ?
            WHERE s.career_id = ?
            ORDER BY s.position ASC
            """,
            (g.user["id"], career_id),
        ).fetchall()
        stats = user_stats(g.user["id"], career_id)
        achievements = get_achievements(g.user["id"], stats)
        return render_template("roadmap.html", career=career, skills=skills, stats=stats, achievements=achievements)

    @app.route("/toggle-skill/<int:skill_id>", methods=["POST"])
    @login_required
    def toggle_skill(skill_id):
        skill = g.db.execute("SELECT * FROM skills WHERE id = ?", (skill_id,)).fetchone()
        if not skill:
            abort(404)
        row = g.db.execute(
            "SELECT * FROM user_progress WHERE user_id = ? AND skill_id = ?",
            (g.user["id"], skill_id),
        ).fetchone()
        completed = 0 if row and row["completed"] else 1
        if row:
            g.db.execute(
                "UPDATE user_progress SET completed = ?, completed_at = ? WHERE id = ?",
                (completed, datetime.now().isoformat(timespec="seconds") if completed else None, row["id"]),
            )
        else:
            g.db.execute(
                "INSERT INTO user_progress (user_id, skill_id, completed, completed_at) VALUES (?, ?, ?, ?)",
                (g.user["id"], skill_id, completed, datetime.now().isoformat(timespec="seconds") if completed else None),
            )
        recalculate_user_level(g.user["id"])
        g.db.commit()
        flash(f"{'+100 XP unlocked' if completed else 'Skill reopened'}: {skill['skill_name']}", "success")
        return redirect(url_for("roadmap", career_id=skill["career_id"]) + f"#skill-{skill_id}")

    return app


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


def current_user():
    user_id = session.get("user_id")
    if user_id is None:
        return None
    return g.db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


def login_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            flash("Please log in to continue.", "error")
            return redirect(url_for("login"))
        return view(**kwargs)

    return wrapped_view


def touch_activity(user):
    today = date.today()
    last_active = date.fromisoformat(user["last_active"]) if user["last_active"] else None
    if last_active == today:
        return
    if last_active == today - timedelta(days=1):
        streak = user["streak_days"] + 1
    else:
        streak = 1
    g.db.execute(
        "UPDATE users SET streak_days = ?, last_active = ? WHERE id = ?",
        (streak, today.isoformat(), user["id"]),
    )
    g.db.commit()


def init_db():
    os.makedirs(BASE_DIR, exist_ok=True)
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            level INTEGER NOT NULL DEFAULT 1,
            xp INTEGER NOT NULL DEFAULT 0,
            selected_career_id INTEGER,
            streak_days INTEGER NOT NULL DEFAULT 1,
            last_active TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (selected_career_id) REFERENCES careers(id)
        );

        CREATE TABLE IF NOT EXISTS careers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            career_name TEXT UNIQUE NOT NULL,
            summary TEXT NOT NULL DEFAULT '',
            generated INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS skills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            career_id INTEGER NOT NULL,
            skill_name TEXT NOT NULL,
            description TEXT NOT NULL,
            duration TEXT NOT NULL,
            topics TEXT NOT NULL,
            resources TEXT NOT NULL,
            position INTEGER NOT NULL,
            FOREIGN KEY (career_id) REFERENCES careers(id)
        );

        CREATE TABLE IF NOT EXISTS user_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            skill_id INTEGER NOT NULL,
            completed INTEGER NOT NULL DEFAULT 0,
            completed_at TEXT,
            UNIQUE(user_id, skill_id),
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (skill_id) REFERENCES skills(id)
        );

        CREATE TABLE IF NOT EXISTS achievements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            icon TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS user_achievements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            achievement_id INTEGER NOT NULL,
            unlocked_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, achievement_id),
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (achievement_id) REFERENCES achievements(id)
        );
        """
    )
    seed_achievements(db)
    seed_careers(db)
    db.commit()
    db.close()


def seed_achievements(db):
    rows = [
        ("first_skill", "First Skill Completed", "You shipped your first step.", "medal"),
        ("streak_7", "7 Day Streak", "A full week of forward motion.", "flame"),
        ("half_roadmap", "50% Roadmap Complete", "You crossed the midpoint.", "target"),
        ("roadmap_master", "Roadmap Master", "Every skill in the active roadmap is complete.", "crown"),
    ]
    db.executemany(
        "INSERT OR IGNORE INTO achievements (code, title, description, icon) VALUES (?, ?, ?, ?)",
        rows,
    )


def seed_careers(db):
    for career_name, skills in CAREER_BLUEPRINTS.items():
        summary = f"A guided path to become a job-ready {career_name.lower()} with projects, practice, and progress tracking."
        cursor = db.execute(
            "INSERT OR IGNORE INTO careers (career_name, summary, generated) VALUES (?, ?, 0)",
            (career_name, summary),
        )
        career = db.execute("SELECT * FROM careers WHERE career_name = ?", (career_name,)).fetchone()
        count = db.execute("SELECT COUNT(*) AS count FROM skills WHERE career_id = ?", (career["id"],)).fetchone()["count"]
        if count:
            continue
        insert_skills(db, career["id"], skills)


def insert_skills(db, career_id, skills):
    db.executemany(
        """
        INSERT INTO skills (career_id, skill_name, description, duration, topics, resources, position)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (
                career_id,
                skill_name,
                description,
                duration,
                json.dumps(topics),
                json.dumps(resources),
                index,
            )
            for index, (skill_name, description, duration, topics, resources) in enumerate(skills, start=1)
        ],
    )


def ensure_career(career_name, generated=False):
    existing = g.db.execute("SELECT * FROM careers WHERE lower(career_name) = lower(?)", (career_name,)).fetchone()
    if existing:
        return existing["id"]
    roadmap_data = generate_roadmap(career_name)
    cursor = g.db.execute(
        "INSERT INTO careers (career_name, summary, generated) VALUES (?, ?, ?)",
        (roadmap_data["career_name"], roadmap_data["summary"], 1 if generated else 0),
    )
    career_id = cursor.lastrowid
    insert_skills(
        g.db,
        career_id,
        [
            (
                item["skill_name"],
                item["description"],
                item["duration"],
                item["topics"],
                item["resources"],
            )
            for item in roadmap_data["skills"]
        ],
    )
    return career_id


def generate_roadmap(career_name):
    ai_data = generate_roadmap_with_openai(career_name)
    if ai_data:
        return ai_data
    return local_ai_style_roadmap(career_name)


def generate_roadmap_with_openai(career_name):
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return None
    model = os.environ.get("OPENAI_MODEL", "gpt-4.1")
    prompt = {
        "role": "user",
        "content": (
            "Create a practical career roadmap as strict JSON with keys career_name, summary, skills. "
            "skills must be 6 to 8 ordered items. Each skill needs skill_name, description, duration, "
            "topics array of 4 short items, resources array of 2 credible resource names. "
            f"Career goal: {career_name}"
        ),
    }
    body = json.dumps(
        {
            "model": model,
            "input": [prompt],
            "text": {
                "format": {
                    "type": "json_schema",
                    "name": "career_roadmap",
                    "strict": True,
                    "schema": {
                        "type": "object",
                        "additionalProperties": False,
                        "required": ["career_name", "summary", "skills"],
                        "properties": {
                            "career_name": {"type": "string"},
                            "summary": {"type": "string"},
                            "skills": {
                                "type": "array",
                                "minItems": 6,
                                "maxItems": 8,
                                "items": {
                                    "type": "object",
                                    "additionalProperties": False,
                                    "required": ["skill_name", "description", "duration", "topics", "resources"],
                                    "properties": {
                                        "skill_name": {"type": "string"},
                                        "description": {"type": "string"},
                                        "duration": {"type": "string"},
                                        "topics": {
                                            "type": "array",
                                            "minItems": 4,
                                            "maxItems": 5,
                                            "items": {"type": "string"},
                                        },
                                        "resources": {
                                            "type": "array",
                                            "minItems": 2,
                                            "maxItems": 4,
                                            "items": {"type": "string"},
                                        },
                                    },
                                },
                            },
                        },
                    },
                }
            },
        }
    ).encode("utf-8")
    request_obj = urllib.request.Request(
        "https://api.openai.com/v1/responses",
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request_obj, timeout=25) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        return None

    text = ""
    for item in payload.get("output", []):
        for content in item.get("content", []):
            if content.get("type") in {"output_text", "text"}:
                text += content.get("text", "")
    try:
        data = json.loads(text)
        return normalize_roadmap_data(data, career_name)
    except (json.JSONDecodeError, TypeError, KeyError):
        return None


def local_ai_style_roadmap(career_name):
    clean_name = " ".join(career_name.split()).title()
    focus = clean_name.replace(" Developer", "").replace(" Engineer", "").replace(" Specialist", "")
    stages = [
        (
            f"{focus} Foundations",
            f"Build the base vocabulary, tools, and mental models needed for {clean_name}.",
            "2 weeks",
            ["Core concepts", "Tool setup", "Terminology", "Practice notes"],
            ["Official docs", "Beginner crash course"],
        ),
        (
            "Technical Toolkit",
            "Learn the primary tools, workflows, and daily habits used by practitioners.",
            "3 weeks",
            ["Workflow", "CLI or IDE", "Debugging", "Documentation"],
            ["Hands-on labs", "Community guide"],
        ),
        (
            "Applied Projects",
            "Turn theory into portfolio-grade practice with guided builds and measurable outcomes.",
            "4 weeks",
            ["Mini projects", "Case studies", "Review loops", "Version control"],
            ["Project-based course", "GitHub examples"],
        ),
        (
            "Specialization",
            f"Choose a high-value branch inside {clean_name} and develop deeper judgment.",
            "4 weeks",
            ["Advanced patterns", "Tradeoffs", "Tool comparison", "Best practices"],
            ["Advanced handbook", "Expert talks"],
        ),
        (
            "Real-World Simulation",
            "Practice realistic scenarios with constraints, deadlines, feedback, and documentation.",
            "3 weeks",
            ["Scenario work", "Quality checks", "Stakeholder notes", "Retrospectives"],
            ["Capstone prompts", "Peer review"],
        ),
        (
            "Portfolio & Interviews",
            "Package your best work, explain your decisions, and prepare for hiring conversations.",
            "2 weeks",
            ["Portfolio", "Resume proof", "Interview drills", "Demo script"],
            ["Portfolio examples", "Interview question bank"],
        ),
    ]
    return {
        "career_name": clean_name,
        "summary": f"An AI-style generated roadmap for becoming a confident {clean_name}. Add OPENAI_API_KEY for live LLM-generated paths.",
        "skills": [
            {
                "skill_name": skill_name,
                "description": description,
                "duration": duration,
                "topics": topics,
                "resources": resources,
            }
            for skill_name, description, duration, topics, resources in stages
        ],
    }


def normalize_roadmap_data(data, fallback_name):
    skills = []
    for item in data.get("skills", [])[:8]:
        topics = item.get("topics") or []
        resources = item.get("resources") or []
        skills.append(
            {
                "skill_name": str(item.get("skill_name", "Skill")).strip()[:80],
                "description": str(item.get("description", "")).strip()[:260],
                "duration": str(item.get("duration", "2 weeks")).strip()[:40],
                "topics": [str(topic).strip()[:40] for topic in topics[:5] if str(topic).strip()],
                "resources": [str(resource).strip()[:60] for resource in resources[:4] if str(resource).strip()],
            }
        )
    if len(skills) < 4:
        return None
    return {
        "career_name": str(data.get("career_name") or fallback_name).strip()[:80],
        "summary": str(data.get("summary") or f"A generated roadmap for {fallback_name}.").strip()[:220],
        "skills": skills,
    }


def ensure_progress_rows(user_id, career_id):
    skills = g.db.execute("SELECT id FROM skills WHERE career_id = ?", (career_id,)).fetchall()
    g.db.executemany(
        "INSERT OR IGNORE INTO user_progress (user_id, skill_id, completed) VALUES (?, ?, 0)",
        [(user_id, skill["id"]) for skill in skills],
    )
    g.db.commit()


def recalculate_user_level(user_id):
    completed = g.db.execute(
        """
        SELECT COUNT(*) AS count
        FROM user_progress
        WHERE user_id = ? AND completed = 1
        """,
        (user_id,),
    ).fetchone()["count"]
    xp = completed * XP_PER_SKILL
    level = level_for_xp(xp)
    g.db.execute("UPDATE users SET xp = ?, level = ? WHERE id = ?", (xp, level, user_id))


def level_for_xp(xp):
    level = 1
    for next_level, required_xp in LEVELS:
        if xp >= required_xp:
            level = next_level
    return level


def next_level_xp(xp):
    for level, required_xp in LEVELS:
        if xp < required_xp:
            return level, required_xp
    return LEVELS[-1][0], LEVELS[-1][1]


def user_stats(user_id, career_id=None):
    user = g.db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if career_id is None:
        career_id = user["selected_career_id"]
    total = completed = 0
    if career_id:
        row = g.db.execute(
            """
            SELECT COUNT(s.id) AS total,
                COALESCE(SUM(CASE WHEN up.completed = 1 THEN 1 ELSE 0 END), 0) AS completed
            FROM skills s
            LEFT JOIN user_progress up ON up.skill_id = s.id AND up.user_id = ?
            WHERE s.career_id = ?
            """,
            (user_id, career_id),
        ).fetchone()
        total = row["total"]
        completed = row["completed"]
    progress = round((completed / total) * 100) if total else 0
    next_level, next_xp = next_level_xp(user["xp"])
    previous_xp = max([required for _level, required in LEVELS if required <= user["xp"]], default=0)
    span = max(next_xp - previous_xp, 1)
    level_progress = min(100, round(((user["xp"] - previous_xp) / span) * 100))
    return {
        "level": user["level"],
        "xp": user["xp"],
        "next_level": next_level,
        "next_xp": next_xp,
        "level_progress": level_progress,
        "skills_total": total,
        "skills_completed": completed,
        "progress": progress,
        "streak_days": user["streak_days"],
    }


def get_achievements(user_id, stats):
    all_rows = g.db.execute("SELECT * FROM achievements ORDER BY id").fetchall()
    unlocked_codes = {
        row["code"]
        for row in g.db.execute(
            """
            SELECT a.code FROM user_achievements ua
            JOIN achievements a ON a.id = ua.achievement_id
            WHERE ua.user_id = ?
            """,
            (user_id,),
        ).fetchall()
    }
    conditions = {
        "first_skill": stats["skills_completed"] >= 1,
        "streak_7": stats["streak_days"] >= 7,
        "half_roadmap": stats["progress"] >= 50,
        "roadmap_master": stats["skills_total"] > 0 and stats["skills_completed"] == stats["skills_total"],
    }
    for row in all_rows:
        if conditions.get(row["code"]) and row["code"] not in unlocked_codes:
            g.db.execute(
                "INSERT OR IGNORE INTO user_achievements (user_id, achievement_id) VALUES (?, ?)",
                (user_id, row["id"]),
            )
            unlocked_codes.add(row["code"])
    g.db.commit()
    return [{**dict(row), "unlocked": row["code"] in unlocked_codes} for row in all_rows]


def progress_chart(user_id):
    rows = g.db.execute(
        """
        SELECT date(completed_at) AS day, COUNT(*) AS count
        FROM user_progress
        WHERE user_id = ? AND completed = 1 AND completed_at IS NOT NULL
        GROUP BY date(completed_at)
        ORDER BY day DESC
        LIMIT 7
        """,
        (user_id,),
    ).fetchall()
    counts_by_day = {row["day"]: row["count"] for row in rows}
    points = []
    for offset in range(6, -1, -1):
        day = date.today() - timedelta(days=offset)
        points.append({"label": day.strftime("%a"), "count": counts_by_day.get(day.isoformat(), 0)})
    max_count = max([point["count"] for point in points] + [1])
    for point in points:
        point["height"] = 16 + round((point["count"] / max_count) * 84)
    return points


def parse_json_list(value):
    try:
        parsed = json.loads(value)
        if isinstance(parsed, list):
            return parsed
    except json.JSONDecodeError:
        pass
    return []


app = create_app()
app.jinja_env.filters["json_list"] = parse_json_list


if __name__ == "__main__":
    init_db()
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )