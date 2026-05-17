"""
app.py  —  Flask web application
Runs TWO versions of the app side by side:
  /vulnerable/...  →  broken routes (injectable)
  /secure/...      →  hardened routes (safe)

Start:  python app.py
Visit:  http://127.0.0.1:5000
"""
import sqlite3, re, time
from flask import Flask, request, render_template, session, redirect, url_for

app = Flask(__name__)
app.secret_key = "lab-secret-not-for-production"
DB = "lab.db"

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

# ══════════════════════════════════════════════════════
#  HOME
# ══════════════════════════════════════════════════════
@app.route("/")
def index():
    return render_template("index.html")

# ══════════════════════════════════════════════════════
#  VULNERABLE ROUTES
# ══════════════════════════════════════════════════════
@app.route("/vulnerable/login", methods=["GET","POST"])
def vuln_login():
    result = None
    sql_shown = None
    error = None
    if request.method == "POST":
        u = request.form.get("username","")
        p = request.form.get("password","")
        sql_shown = f"SELECT * FROM users WHERE username='{u}' AND password='{p}'"
        try:
            conn = get_db()
            row = conn.execute(sql_shown).fetchone()
            conn.close()
            if row:
                result = dict(row)
            else:
                error = "Login failed."
        except Exception as e:
            error = f"DB Error: {e}"
    return render_template("vuln_login.html",
                           result=result, sql=sql_shown, error=error)

@app.route("/vulnerable/search", methods=["GET","POST"])
def vuln_search():
    rows = []
    sql_shown = None
    error = None
    if request.method == "POST":
        kw = request.form.get("keyword","")
        sql_shown = f"SELECT name, price FROM products WHERE name LIKE '%{kw}%'"
        try:
            conn = get_db()
            rows = conn.execute(sql_shown).fetchall()
            rows = [dict(r) for r in rows]
            conn.close()
        except Exception as e:
            error = f"DB Error: {e}"
    return render_template("vuln_search.html",
                           rows=rows, sql=sql_shown, error=error)

@app.route("/vulnerable/lookup", methods=["GET","POST"])
def vuln_lookup():
    found = None
    sql_shown = None
    error = None
    if request.method == "POST":
        uid = request.form.get("uid","")
        sql_shown = f"SELECT id FROM users WHERE id={uid}"
        try:
            conn = get_db()
            row = conn.execute(sql_shown).fetchone()
            conn.close()
            found = row is not None
        except Exception as e:
            error = f"DB Error: {e}"
    return render_template("vuln_lookup.html",
                           found=found, sql=sql_shown, error=error)

# Time-based blind (4th attack) — vulnerable route
@app.route("/vulnerable/timedelay", methods=["GET","POST"])
def vuln_timedelay():
    elapsed = None
    sql_shown = None
    error = None
    result = None
    if request.method == "POST":
        uid = request.form.get("uid","")
        # SQLite has no SLEEP() but we simulate the timing side-channel
        # by doing a heavy recursive CTE when condition is true
        sql_shown = (
            f"SELECT CASE WHEN (SELECT COUNT(*) FROM users WHERE id={uid} "
            f"AND (SELECT COUNT(*) FROM sqlite_master)>=0) > 0 "
            f"THEN (WITH RECURSIVE r(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM r WHERE x<2000000) SELECT MAX(x) FROM r) "
            f"ELSE 0 END"
        )
        try:
            conn = get_db()
            t0 = time.perf_counter()
            row = conn.execute(sql_shown).fetchone()
            elapsed = round((time.perf_counter() - t0) * 1000, 1)
            conn.close()
            result = row[0] if row else None
        except Exception as e:
            error = f"DB Error: {e}"
    return render_template("vuln_timedelay.html",
                           elapsed=elapsed, sql=sql_shown,
                           error=error, result=result)

# ══════════════════════════════════════════════════════
#  SECURE ROUTES
# ══════════════════════════════════════════════════════
@app.route("/secure/login", methods=["GET","POST"])
def sec_login():
    result = None
    blocked = None
    error = None
    sql_shown = "SELECT * FROM users WHERE username=? AND password=?"
    if request.method == "POST":
        u = request.form.get("username","")
        p = request.form.get("password","")
        try:
            conn = get_db()
            row = conn.execute(sql_shown,(u,p)).fetchone()
            conn.close()
            if row:
                result = dict(row)
                result.pop("password", None)   # never expose password
            else:
                error = "Login failed."
        except Exception as e:
            error = f"DB Error: {e}"
    return render_template("sec_login.html",
                           result=result, sql=sql_shown,
                           blocked=blocked, error=error)

@app.route("/secure/search", methods=["GET","POST"])
def sec_search():
    rows = []
    blocked = None
    sql_shown = "SELECT name, price FROM products WHERE name LIKE ?"
    if request.method == "POST":
        kw = request.form.get("keyword","")
        if not re.match(r'^[a-zA-Z0-9 ]*$', kw):
            blocked = f"Input rejected — illegal characters in: {repr(kw)}"
        else:
            conn = get_db()
            rows = conn.execute(sql_shown, (f"%{kw}%",)).fetchall()
            rows = [dict(r) for r in rows]
            conn.close()
    return render_template("sec_search.html",
                           rows=rows, sql=sql_shown, blocked=blocked)

@app.route("/secure/lookup", methods=["GET","POST"])
def sec_lookup():
    found = None
    blocked = None
    sql_shown = "SELECT id FROM users WHERE id=?"
    if request.method == "POST":
        uid = request.form.get("uid","")
        if not uid.strip().isdigit():
            blocked = f"Input rejected — expected integer, got: {repr(uid)}"
        else:
            conn = get_db()
            row = conn.execute(sql_shown,(int(uid),)).fetchone()
            conn.close()
            found = row is not None
    return render_template("sec_lookup.html",
                           found=found, sql=sql_shown, blocked=blocked)

@app.route("/secure/timedelay", methods=["GET","POST"])
def sec_timedelay():
    found = None
    blocked = None
    elapsed = None
    sql_shown = "SELECT id FROM users WHERE id=?"
    if request.method == "POST":
        uid = request.form.get("uid","")
        if not uid.strip().isdigit():
            blocked = f"Input rejected — not an integer: {repr(uid)}"
        else:
            conn = get_db()
            t0 = time.perf_counter()
            row = conn.execute(sql_shown,(int(uid),)).fetchone()
            elapsed = round((time.perf_counter()-t0)*1000,1)
            conn.close()
            found = row is not None
    return render_template("sec_timedelay.html",
                           found=found, sql=sql_shown,
                           blocked=blocked, elapsed=elapsed)

if __name__ == "__main__":
    app.run(debug=True, port=5000)
