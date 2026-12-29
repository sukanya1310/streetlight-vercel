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

from flask import Flask, Response, jsonify, request, send_from_directory
from werkzeug.middleware.proxy_fix import ProxyFix

INDEX_HTML = r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Streetlight Hub | Fault Reporting</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f6fa;color:#18243a;font-family:Segoe UI,Arial,sans-serif;font-size:14px}button,input,select,textarea{font:inherit}button{cursor:pointer}button:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible{outline:3px solid #64a8ff;outline-offset:2px}.shell{display:grid;grid-template-columns:228px minmax(0,1fr);min-height:100vh}.side{background:#111c30;color:#afbdd2;padding:30px 18px;display:flex;flex-direction:column;gap:8px}.brand{display:flex;align-items:center;gap:11px;color:white;font-size:26px;font-weight:750;letter-spacing:-1px;padding:0 8px 30px}.brandmark{width:39px;height:39px;border-radius:13px;background:#ffc55b;color:#17243a;display:grid;place-items:center}.brand small{display:block;font-size:10px;color:#9caec7;letter-spacing:1.7px;font-weight:600}.navlabel{font-size:10px;letter-spacing:1.8px;color:#8193ae;font-weight:700;margin:14px 12px 6px}.nav{display:flex;align-items:center;gap:12px;text-align:left;border:0;border-radius:9px;padding:13px 12px;background:transparent;color:#afbdd2;font-weight:600}.nav svg,.ico{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round;flex-shrink:0}.nav.active{background:#263a56;color:#fff;box-shadow:inset 3px 0 #ffc55b}.nav:hover{background:#22334c}.sidefoot{margin-top:auto;padding:18px 10px 0;border-top:1px solid #33425a;font-size:12px;line-height:1.6}.main{min-width:0;padding:0 34px 36px;max-width:1600px;width:100%;margin:auto}.top{height:69px;border-bottom:1px solid #dce3ed;display:flex;align-items:center;justify-content:space-between;color:#66758b;font-size:13px}.badge{display:inline-flex;align-items:center;gap:7px;border-radius:20px;background:#e8f1ed;color:#276a4e;padding:6px 11px;font-size:12px;font-weight:650}.dot{width:8px;height:8px;border-radius:50%;background:currentColor;display:inline-block}.hero{display:flex;align-items:center;justify-content:space-between;gap:18px;margin:29px 0 23px}.eyebrow{font-size:11px;font-weight:750;letter-spacing:1.8px;color:#50729e;text-transform:uppercase}h1{font-size:clamp(27px,3vw,42px);letter-spacing:-1.8px;line-height:1.12;margin:7px 0 8px}h2{font-size:20px;letter-spacing:-.55px;margin:0}p{margin:0;line-height:1.55}.muted{color:#68788f}.primary{background:#f6ba48;color:#192438;border:1px solid #e8aa37;border-radius:9px;padding:12px 17px;font-weight:700;display:inline-flex;align-items:center;justify-content:center;gap:8px;white-space:nowrap}.primary:hover{background:#ffca65}.secondary{border:1px solid #d6deea;border-radius:8px;background:white;padding:9px 13px;color:#344966;font-weight:600}.secondary:hover{background:#f1f5fa}.stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin-bottom:22px}.card{background:white;border:1px solid #dfe5ee;border-radius:15px;box-shadow:0 3px 12px #18243a06;min-width:0}.stat{padding:17px 18px}.stathead{display:flex;align-items:center;justify-content:space-between;gap:6px;color:#586b84;font-size:13px;font-weight:600}.staticon{width:34px;height:34px;border-radius:10px;display:grid;place-items:center}.blue{background:#e6efff;color:#3468ba}.amber{background:#fff1d6;color:#aa680b}.purple{background:#eee8ff;color:#7354bd}.green{background:#e2f3ea;color:#27825b}.number{font-size:36px;font-weight:730;letter-spacing:-1.7px;line-height:1.3;margin-top:4px}.statnote{font-size:12px;color:#718096}.grid{display:grid;grid-template-columns:minmax(0,1.65fr) minmax(235px,.75fr);gap:18px;margin-bottom:22px}.cardhead{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:19px 20px 15px}.sub{font-size:12px;color:#718096;margin-top:3px}.map{position:relative;overflow:hidden;background:#e5e9e2;margin:0 12px;border-radius:11px;aspect-ratio:1.85;min-height:210px}.map svg{width:100%;height:100%;display:block;position:absolute;inset:0}.mapmarker{position:absolute;transform:translate(-50%,-100%);border:2px solid white;border-radius:50% 50% 50% 5px;width:28px;height:28px;rotate:-45deg;box-shadow:0 2px 5px #17243a55;display:grid;place-items:center;padding:0}.mapmarker span{rotate:45deg;color:white;font-size:13px;font-weight:800}.mapmarker:hover{scale:1.15}.marker-reported{background:#d97724}.marker-progress{background:#665ac8}.marker-resolved{background:#24835e}.maptag{position:absolute;left:9px;top:9px;background:#ffffffed;border-radius:6px;padding:5px 8px;font-size:10px;color:#516176;font-weight:650}.legend{display:flex;gap:16px;flex-wrap:wrap;padding:13px 20px 16px;font-size:12px;color:#617189}.legend span{display:flex;align-items:center;gap:6px}.activity{padding:0 19px 16px}.activityitem{display:flex;gap:11px;padding:12px 0;border-bottom:1px solid #edf0f5;align-items:flex-start}.activityitem:last-child{border:0}.activityicon{width:30px;height:30px;border-radius:10px;display:grid;place-items:center;flex-shrink:0;font-size:15px;font-weight:700}.activityitem strong{display:block;font-size:13px}.activityitem p{font-size:12px;color:#718096}.tablewrap{overflow-x:auto}table{border-collapse:collapse;width:100%;text-align:left;white-space:nowrap}th{background:#f7f9fc;color:#63748c;font-size:11px;letter-spacing:.65px;text-transform:uppercase;font-weight:700}th,td{padding:13px 19px;border-bottom:1px solid #e7ecf3}tr:last-child td{border-bottom:0}td{font-size:13px}td strong{display:block;color:#20314b}.id{font-size:11px;color:#718096;margin-top:3px}.pill{display:inline-flex;align-items:center;gap:6px;border-radius:30px;padding:5px 9px;font-size:11px;font-weight:700}.reported{background:#fff0dc;color:#9b530c}.progress{background:#eee9ff;color:#5944a5}.resolved{background:#e0f3e8;color:#236b48}.priority{font-weight:650}.high{color:#b64b3b}.medium{color:#976315}.low{color:#36765e}.filters{display:flex;gap:9px;flex-wrap:wrap;padding:0 20px 15px}.filters input{flex:1;min-width:160px}.field,input,select,textarea{border:1px solid #d4deeb;border-radius:8px;background:white;color:#253550;padding:10px 11px}textarea{resize:vertical}.linkbtn{background:none;border:0;color:#315e9f;font-weight:650;padding:5px}.hidden{display:none!important}.empty{padding:22px;color:#68788f}.footer{font-size:12px;color:#78869a;margin-top:17px}.overlay{position:fixed;inset:0;background:#101b30a8;display:grid;place-items:center;padding:16px;z-index:5}.modal{background:white;border-radius:17px;width:min(480px,100%);max-height:94vh;overflow:auto;padding:23px;box-shadow:0 20px 70px #101b3044}.modalhead{display:flex;align-items:center;justify-content:space-between;margin-bottom:12px}.close{border:0;background:#eef2f8;border-radius:8px;width:32px;height:32px;color:#3b4b63;font-size:20px}.formgrid{display:grid;gap:13px;margin-top:15px}.formgrid label{font-weight:650;display:grid;gap:6px;font-size:13px}.formgrid .pair{display:grid;grid-template-columns:1fr 1fr;gap:10px}.toast{position:fixed;bottom:20px;right:20px;background:#152b42;color:white;border-radius:10px;padding:12px 17px;z-index:9;box-shadow:0 4px 15px #0003}.notice{background:#eaf1fb;border:1px solid #d6e4f6;color:#456184;padding:12px 15px;border-radius:10px;margin-bottom:18px;font-size:13px}.maplarge{aspect-ratio:1.9;min-height:300px}.mobilebrand{display:none}
@media(max-width:1050px){.shell{grid-template-columns:185px minmax(0,1fr)}.main{padding:0 22px 25px}.grid{grid-template-columns:1fr}.activity{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.activityitem{border:0}.stat{padding:13px}.stathead{font-size:12px}}@media(max-width:700px){.shell{display:block}.side{padding:10px 12px;flex-direction:row;align-items:center;gap:5px;flex-wrap:wrap}.brand{padding:0 5px;font-size:20px;margin-right:auto}.brandmark{width:30px;height:30px}.brand small,.navlabel,.sidefoot{display:none}.nav{padding:8px;gap:5px;font-size:12px}.nav svg{width:16px;height:16px}.main{padding:0 13px 22px}.top{height:48px}.hero{margin:20px 0;align-items:flex-start;flex-wrap:wrap}.stats{grid-template-columns:repeat(2,1fr);gap:9px}.activity{display:block}.activityitem{border-bottom:1px solid #edf0f5}.cardhead{padding:14px}.map{min-height:190px}.legend{gap:9px}.maplarge{min-height:290px}}

.authscreen{min-height:100vh;display:grid;grid-template-columns:1fr 1fr;background:#f4f6fa}
.authart{position:relative;overflow:hidden;background:linear-gradient(160deg,#101c30 10%,#213855 65%,#384b60);color:#fff;padding:clamp(24px,5vw,70px);display:flex;flex-direction:column;justify-content:space-between;min-height:520px}
.authart .brand{padding:0;z-index:1}.authart svg.scene{position:absolute;inset:0;width:100%;height:100%}
.artcopy{position:relative;z-index:1;max-width:440px;padding-top:270px}.artcopy h2{font-size:clamp(30px,4vw,55px);line-height:1.08;letter-spacing:-2px;margin:12px 0}.artcopy p{color:#c2d1e2;font-size:16px}
.authformwrap{display:grid;place-items:center;padding:28px}.authpanel{width:min(420px,100%);background:white;border:1px solid #dfe5ee;border-radius:18px;padding:clamp(22px,3vw,38px);box-shadow:0 10px 40px #18243a0c}
.autheyebrow{font-size:11px;font-weight:750;letter-spacing:1.7px;color:#50729e}.authtabs{display:flex;background:#eff3f8;border-radius:10px;padding:4px;margin:22px 0 16px;gap:3px}.authtabs button{flex:1;border:0;background:transparent;border-radius:7px;padding:9px 5px;color:#52647b;font-size:13px;font-weight:650}.authtabs button.selected{background:white;color:#203b60;box-shadow:0 1px 4px #203b6020}.autherror{color:#ad4034;font-size:13px;min-height:0}.autherror:empty{display:none}.accountbar{display:flex;align-items:center;gap:12px}.accountbar .secondary{padding:6px 10px}
@media(max-width:760px){.authscreen{grid-template-columns:1fr}.authart{min-height:155px;padding:18px 22px}.artcopy{padding-top:15px}.artcopy h2{font-size:25px;letter-spacing:-.8px;margin:5px 0}.artcopy p,.artcopy .eyebrow{display:none}.authart svg.scene{opacity:.25}.authformwrap{padding:15px}}
.primary{background:#70d9be;border-color:#52bda2;color:#12382e}.primary:hover{background:#91e7d0}
.brandmark{background:#70d9be}.nav.active{box-shadow:inset 3px 0 #70d9be}
.authart{background:linear-gradient(155deg,#102a35,#173f49 62%,#31626a)}
.eyebrow,.autheyebrow{color:#287b6d}.authart .eyebrow{color:#70d9be!important}
.accountbar{flex-wrap:wrap;justify-content:flex-end}
</style>
</head>
<body>
<svg xmlns="http://www.w3.org/2000/svg" width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
<symbol id="bulb" viewBox="0 0 24 24"><path d="M9 18h6m-5 3h4M8.4 14.5a7 7 0 1 1 7.2 0c-1 .7-1.6 1.6-1.6 3.5h-4c0-1.9-.6-2.8-1.6-3.5Z"/></symbol>
<symbol id="dash" viewBox="0 0 24 24"><rect x="3" y="3" width="8" height="8" rx="2"/><rect x="13" y="3" width="8" height="5" rx="2"/><rect x="3" y="13" width="8" height="8" rx="2"/><rect x="13" y="10" width="8" height="11" rx="2"/></symbol>
<symbol id="list" viewBox="0 0 24 24"><path d="M8 6h13M8 12h13M8 18h13M3 6h1m-1 6h1m-1 6h1"/></symbol>
<symbol id="mapico" viewBox="0 0 24 24"><path d="m3 6 6-3 6 3 6-3v15l-6 3-6-3-6 3Zm6-3v15m6-12v15"/></symbol>
<symbol id="plus" viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></symbol>
<symbol id="alert" viewBox="0 0 24 24"><path d="m12 3 10 18H2Zm0 6v5m0 3v.2"/></symbol>
<symbol id="tool" viewBox="0 0 24 24"><path d="M14 5a6 6 0 0 0-7 8l-4 4a2.8 2.8 0 0 0 4 4l5-5a6 6 0 0 0 8-7l-4 4-4-4Z"/></symbol>
<symbol id="check" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/></symbol>
</defs></svg>
<section class="authscreen" id="auth">
<div class="authart">
<svg class="scene" viewBox="0 0 600 800" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
<defs><radialGradient id="lampGlow"><stop stop-color="#ffd88b" stop-opacity=".8"/><stop offset=".45" stop-color="#eeb85a" stop-opacity=".25"/><stop offset="1" stop-color="#eeb85a" stop-opacity="0"/></radialGradient><linearGradient id="road" x2="0" y2="1"><stop stop-color="#233951"/><stop offset="1" stop-color="#111c30"/></linearGradient></defs>
<circle cx="355" cy="245" r="200" fill="url(#lampGlow)"/>
<g fill="#192b40" opacity=".8"><path d="M0 540V390h45v-45h55v195zm95 0V414h70v-30h36v156zm317 0V385h55v-55h54v210zm95 0V410h65v-35h40v165z"/></g>
<path d="M0 600L280 510 600 574V800H0Z" fill="url(#road)"/>
<path d="M0 694L278 525 600 604M80 800L290 534" stroke="#53647a" stroke-width="2" fill="none"/>
<path d="M274 542V263Q274 226 315 225L352 225" fill="none" stroke="#101c2d" stroke-width="13" stroke-linecap="round"/>
<path d="M271 541V262Q271 224 314 222L350 222" fill="none" stroke="#53647a" stroke-width="3"/>
<rect x="337" y="220" width="48" height="12" rx="6" fill="#f7c567"/><path d="M344 232h33" stroke="#fff1c9" stroke-width="4" stroke-linecap="round"/>
<path d="M270 540h15l6 12h-26Z" fill="#101c2d"/>
</svg>
<div class="brand"><div class="brandmark"><svg class="ico"><use href="#bulb"/></svg></div><div>Streetlight<small>CITY SERVICES</small></div></div>
<div class="artcopy"><div class="eyebrow" style="color:#ffc55b">Streetlight services</div><h2>Streetlight Fault Report</h2><p>Report faulty lights and follow maintenance progress in your community.</p></div>
</div>
<div class="authformwrap"><div class="authpanel" id="authPanel"></div></div>
</section><div class="shell hidden" id="shell">
<aside class="side">
<div class="brand"><div class="brandmark"><svg class="ico" style="width:26px;height:26px"><use href="#bulb"/></svg></div><div>Streetlight<small>CITY SERVICES</small></div></div>
<div class="navlabel">Workspace</div>
<button class="nav active" data-view="dashboard"><svg><use href="#dash"/></svg>Dashboard</button>
<button class="nav" data-view="reports"><svg><use href="#list"/></svg>Fault reports</button>
<button class="nav" data-view="mapview"><svg><use href="#mapico"/></svg>Fault map</button>
<div class="sidefoot"><strong id="sideRole" style="color:#e0e9f6"></strong><br><strong style="color:#e0e9f6">Streetlight Hub</strong><br>Local database<br>Streetlight management</div>
</aside>
<main class="main">
<div class="top"><span>Streetlight Hub / Fault reporting</span><div class="accountbar"><span id="accountName"></span><button id="logout" class="secondary">Sign out</button></div></div>
<section class="hero"><div><div class="eyebrow">Infrastructure monitoring</div><h1 id="title">Streetlight dashboard</h1><p class="muted" id="subtitle">Track streetlight faults and maintenance in one place.</p></div><button class="primary" id="newReport"><svg class="ico"><use href="#plus"/></svg>Report a fault</button></section>
<section id="dashboard">
<div class="stats" id="stats"></div>
<div class="grid">
<article class="card"><div class="cardhead"><div><h2>Fault locations</h2><p class="sub">Illustrative district map · select a pin</p></div><button class="secondary" data-go="mapview">Expand</button></div><div class="map" id="smallMap"></div><div class="legend"></div></article>
<article class="card"><div class="cardhead"><div><h2>Recent activity</h2><p class="sub">Latest submitted reports</p></div></div><div class="activity" id="activity"></div></article>
</div>
<article class="card"><div class="cardhead"><div><h2>Recent fault reports</h2><p class="sub">Latest entries in the portal</p></div><button class="linkbtn" data-go="reports">View all →</button></div><div class="tablewrap"><table><thead><tr><th>Report / location</th><th>Fault type</th><th>Priority</th><th>Status</th><th></th></tr></thead><tbody id="recentRows"></tbody></table></div></article>
</section>
<section id="reports" class="hidden"><article class="card"><div class="cardhead"><div><h2>All fault reports</h2><p class="sub">Search, filter and update maintenance status.</p></div></div><div class="filters"><input id="search" placeholder="Search location, ID or fault type" aria-label="Search reports"><select id="filter" aria-label="Filter by status"><option value="all">All statuses</option><option value="reported">Reported</option><option value="progress">In progress</option><option value="resolved">Resolved</option></select></div><div class="tablewrap"><table><thead><tr><th>Report / location</th><th>Fault type</th><th>Priority</th><th>Status</th><th></th></tr></thead><tbody id="allRows"></tbody></table></div></article></section>
<section id="mapview" class="hidden"><article class="card"><div class="cardhead"><div><h2>District fault map</h2><p class="sub">Illustrative locations, not a live geographic map.</p></div></div><div class="map maplarge" id="largeMap"></div><div class="legend"></div></article></section>
<p class="footer">Streetlight Hub · Demo data and browser-local storage</p>
</main></div>
<div class="overlay hidden" id="overlay"><div class="modal" role="dialog" aria-modal="true" aria-labelledby="modalTitle"><div class="modalhead"><h2 id="modalTitle"></h2><button class="close" id="close" aria-label="Close">×</button></div><div id="modalBody"></div></div></div>
<div id="toast" class="toast hidden" role="status"></div>
<script src="/app.js"></script>
</body>
</html>

"""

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
    return Response(INDEX_HTML, mimetype="text/html")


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


