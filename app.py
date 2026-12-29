import hashlib
import hmac
import os
import secrets
import psycopg
from psycopg.rows import dict_row
import threading
import time
from contextlib import closing
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory
from werkzeug.middleware.proxy_fix import ProxyFix

ROOT = Path(__file__).resolve().parent
TYPES = ["Light not working", "Flickering light", "Daytime operation",
         "Damaged pole", "Exposed wiring"]
AREAS = {"center": (34, 43), "west": (18, 65), "market": (64, 47), "station": (76, 73)}
app = Flask(__name__, static_folder=None)
app.config["MAX_CONTENT_LENGTH"] = 8192
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_for=0, x_host=0)


class Database:
    def __init__(self):
        url = os.environ.get("DATABASE_URL")
        if not url:
            raise RuntimeError("Set DATABASE_URL in Vercel environment variables.")
        self.conn = psycopg.connect(url, row_factory=dict_row, connect_timeout=10, prepare_threshold=None)

    def execute(self, sql, params=()):
        return self.conn.execute(sql.replace("?", "%s"), params)

    def __enter__(self):
        return self

    def __exit__(self, kind, value, traceback):
        if kind:
            self.conn.rollback()
        else:
            self.conn.commit()

    def close(self):
        self.conn.close()


def connect():
    return Database()


def hash_password(password):
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 600000)
    return salt + ":" + digest.hex()


def verify_password(password, stored):
    salt, expected = stored.split(":", 1)
    actual = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 600000).hex()
    return hmac.compare_digest(actual, expected)


def credentials_ok(name, password):
    return (isinstance(name, str) and 3 <= len(name) <= 40
            and all(c.isalnum() or c in "_-." for c in name)
            and isinstance(password, str) and 10 <= len(password) <= 128)


def initialize():
    with closing(connect()) as db, db:
        db.execute("SELECT pg_advisory_xact_lock(12987346)")
        for statement in """
        CREATE TABLE IF NOT EXISTS users (
          id BIGSERIAL PRIMARY KEY, username TEXT NOT NULL,
          password TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('user','admin')));
        CREATE UNIQUE INDEX IF NOT EXISTS users_name_lower ON users(lower(username));
        CREATE TABLE IF NOT EXISTS sessions (
          token TEXT PRIMARY KEY, user_id BIGINT NOT NULL REFERENCES users(id),
          csrf TEXT NOT NULL, expires BIGINT NOT NULL);
        CREATE TABLE IF NOT EXISTS reports (
          id BIGSERIAL PRIMARY KEY, user_id BIGINT NOT NULL REFERENCES users(id),
          location TEXT NOT NULL, type TEXT NOT NULL, priority TEXT NOT NULL,
          notes TEXT NOT NULL, status TEXT NOT NULL, x REAL NOT NULL, y REAL NOT NULL,
          at BIGINT NOT NULL);
        CREATE TABLE IF NOT EXISTS rate_limits (
          ip TEXT PRIMARY KEY, window_id BIGINT NOT NULL, count INTEGER NOT NULL);
        """.split(";"):
            if statement.strip():
                db.execute(statement)
        if not db.execute("SELECT 1 FROM users WHERE role='admin' LIMIT 1").fetchone():
            password = os.environ.get("STREETLIGHT_ADMIN_PASSWORD", "")
            if not 10 <= len(password) <= 128:
                raise RuntimeError("Set STREETLIGHT_ADMIN_PASSWORD to a private password of 10–128 characters.")
            db.execute("INSERT INTO users(username,password,role) VALUES('admin',?,'admin')",
                       (hash_password(password),))


_initialized = False
_init_lock = threading.Lock()


@app.before_request
def ensure_database():
    global _initialized
    if not _initialized:
        with _init_lock:
            if not _initialized:
                try:
                    initialize()
                except Exception:
                    app.logger.exception("Database initialization failed")
                    return jsonify(error="Database setup failed. Check Vercel environment variables and logs."), 503
                _initialized = True


def session(db):
    token = request.cookies.get("streetlight_session", "")
    digest = hashlib.sha256(token.encode()).hexdigest()
    return db.execute("""SELECT users.id,username,role,csrf,sessions.token
        FROM sessions JOIN users ON users.id=sessions.user_id
        WHERE token=? AND expires>?""", (digest, int(time.time()))).fetchone()


def error(message, status=400):
    return jsonify(error=message), status


def start_session(db, user_id):
    token = secrets.token_urlsafe(32)
    csrf = secrets.token_urlsafe(24)
    db.execute("DELETE FROM sessions WHERE expires<=?", (int(time.time()),))
    db.execute("INSERT INTO sessions VALUES(?,?,?,?)",
               (hashlib.sha256(token.encode()).hexdigest(), user_id, csrf, int(time.time()) + 28800))
    res = jsonify(ok=True)
    res.set_cookie("streetlight_session", token, max_age=28800, httponly=True,
                   secure=True, samesite="Strict", path="/")
    return res


@app.before_request
def check_origin():
    if request.method == "POST":
        if request.headers.get("Origin") != request.host_url.rstrip("/"):
            return error("Invalid request origin.", 403)
        if not request.is_json:
            return error("JSON required.", 415)


@app.after_request
def headers(res):
    res.headers["Cache-Control"] = "no-store"
    res.headers["X-Content-Type-Options"] = "nosniff"
    res.headers["X-Frame-Options"] = "DENY"
    res.headers["Referrer-Policy"] = "same-origin"
    res.headers["Content-Security-Policy"] = (
        "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data:; object-src 'none'; base-uri 'self'; frame-ancestors 'none'")
    if request.is_secure:
        res.headers["Strict-Transport-Security"] = "max-age=31536000"
    return res


@app.get("/")
def index():
    return send_from_directory(ROOT, "index.html")


@app.get("/app.js")
def javascript():
    return send_from_directory(ROOT, "app.js")


@app.get("/api/me")
def me():
    with closing(connect()) as db:
        user = session(db)
        return jsonify(user={k: user[k] for k in ("username", "role", "csrf")} if user else None,
                       setupRequired=False)


@app.get("/api/reports")
def list_reports():
    with closing(connect()) as db:
        user = session(db)
        if not user:
            return error("Please sign in.", 401)
        sql, args = "SELECT * FROM reports", ()
        if user["role"] != "admin":
            sql += " WHERE user_id=?"
            args = (user["id"],)
        result = []
        for row in db.execute(sql + " ORDER BY at DESC", args):
            r = dict(row)
            r["id"] = "SL-" + str(r["id"]).zfill(4)
            result.append(r)
        return jsonify(reports=result)


@app.post("/api/<action>")
def api(action):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return error("Invalid JSON.")
    with closing(connect()) as db, db:
        if action in ("login", "register"):
            name, password = data.get("username"), data.get("password")
            if not isinstance(name, str) or not isinstance(password, str):
                return error("Invalid credentials.")
            name = name.strip()
            address = (request.headers.get("x-forwarded-for") or request.remote_addr or "unknown").split(",")[0].strip()
            ip = hashlib.sha256(address.encode()).hexdigest()
            window_id = int(time.time() // 60)
            count = db.execute("""INSERT INTO rate_limits(ip,window_id,count) VALUES(?,?,1)
                ON CONFLICT(ip) DO UPDATE SET
                count=CASE WHEN rate_limits.window_id=EXCLUDED.window_id THEN rate_limits.count+1 ELSE 1 END,
                window_id=EXCLUDED.window_id RETURNING count""", (ip, window_id)).fetchone()["count"]
            if count > 20:
                return error("Too many attempts. Try again in a minute.", 429)
            if not credentials_ok(name, password):
                return error("Use a valid username and a password of 10–128 characters.")
            if action == "register":
                try:
                    cur = db.execute("INSERT INTO users(username,password,role) VALUES(?,?,'user') RETURNING id",
                                     (name, hash_password(password)))
                except psycopg.IntegrityError:
                    return error("Username already exists.", 409)
                user_id = cur.fetchone()["id"]
            else:
                user = db.execute("SELECT * FROM users WHERE lower(username)=lower(?)", (name,)).fetchone()
                if (not user or user["role"] != data.get("role", "user")
                    or not verify_password(password, user["password"])):
                    return error("Incorrect username or password.", 401)
                user_id = user["id"]
            return start_session(db, user_id)
        user = session(db)
        if not user:
            return error("Please sign in.", 401)
        if not hmac.compare_digest(request.headers.get("X-CSRF-Token", ""), user["csrf"]):
            return error("Refresh the page and try again.", 403)
        if action == "logout":
            db.execute("DELETE FROM sessions WHERE token=?", (user["token"],))
            res = jsonify(ok=True)
            res.delete_cookie("streetlight_session", path="/", secure=True, httponly=True, samesite="Strict")
            return res
        if action == "password":
            current, new = data.get("current"), data.get("new")
            if not isinstance(current, str) or len(current) > 128 or not isinstance(new, str) or not 10 <= len(new) <= 128:
                return error("New password must be 10–128 characters.")
            stored = db.execute("SELECT password FROM users WHERE id=?", (user["id"],)).fetchone()
            if not verify_password(current, stored["password"]):
                return error("Current password is incorrect.")
            db.execute("UPDATE users SET password=? WHERE id=?", (hash_password(new), user["id"]))
            db.execute("DELETE FROM sessions WHERE user_id=? AND token<>?", (user["id"], user["token"]))
            return jsonify(ok=True)
        if action == "reports":
            location, kind = data.get("location"), data.get("type")
            priority, notes, area = data.get("priority"), data.get("notes", ""), data.get("area", "center")
            if (not isinstance(location, str) or not 1 <= len(location.strip()) <= 100
                or kind not in TYPES or priority not in ("Low", "Medium", "High")
                or not isinstance(notes, str) or len(notes) > 600
                or not isinstance(area, str) or area not in AREAS):
                return error("Please check the report fields.")
            x, y = AREAS[area]
            db.execute("""INSERT INTO reports(user_id,location,type,priority,notes,status,x,y,at)
                VALUES(?,?,?,?,?,'reported',?,?,?)""",
                       (user["id"], location.strip(), kind, priority, notes, x, y, int(time.time()*1000)))
            return jsonify(ok=True), 201
        if action == "status":
            if user["role"] != "admin":
                return error("Admin access required.", 403)
            rid, status = data.get("id"), data.get("status")
            if (not isinstance(rid, str) or not rid.startswith("SL-") or not rid[3:].isdigit()
                or len(rid) > 20 or status not in ("reported", "progress", "resolved")):
                return error("Invalid report or status.")
            cur = db.execute("UPDATE reports SET status=? WHERE id=?", (status, int(rid[3:])))
            if not cur.rowcount:
                return error("Report not found.", 404)
            return jsonify(ok=True)
    return error("Not found.", 404)


