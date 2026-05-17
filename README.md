# SQL Injection Lab — Attack & Defense

A complete SQL injection demonstration project built in **Python + Flask + SQLite**.  
Built for the INSA summer camp — practical security project.

> **Educational use only.** All attacks target a local database on your own machine.

---

## What this project demonstrates

| Attack | Type | What it does |
|--------|------|-------------|
| Attack 1 | Login bypass | Logs in as admin with no password using `admin'--` |
| Attack 2 | UNION extraction | Dumps any table through a product search box |
| Attack 3 | Blind boolean | Extracts admin password character by character with only yes/no responses |
| Attack 4 | Time-based blind | Infers data from response time with zero output from the app |

Each attack has a matching secure version that blocks it completely.

---

## Project structure

```
sqli_lab/
├── setup_db.py          ← creates lab.db (run this first)
├── app.py               ← Flask web app (8 routes)
├── cli.py               ← colored terminal UI
├── .gitignore
├── README.md
└── templates/
    ├── base.html
    ├── index.html
    ├── vuln_login.html      attack 1
    ├── vuln_search.html     attack 2
    ├── vuln_lookup.html     attack 3
    ├── vuln_timedelay.html  attack 4
    ├── sec_login.html       defense 1
    ├── sec_search.html      defense 2
    ├── sec_lookup.html      defense 3
    └── sec_timedelay.html   defense 4
```

---

## Setup and run

### 1. Install Flask
```bash
pip install flask
```

### 2. Create the database
```bash
python setup_db.py
```

You will see:
```
[+] lab.db created — users / products / secret_data
[+] Credentials: admin/Sup3rS3cr3t!  alice/alice1234  bob/bobpass99
```

### 3a. Run the web app
```bash
python app.py
```
Open your browser at: **http://127.0.0.1:5000**

### 3b. Or run the terminal version
```bash
python cli.py
```

---

## Attack payloads to try

### Attack 1 — Login bypass (Vulnerable Login page)
```
Username:  admin'--
Password:  anything
```
```
Username:  ' OR '1'='1'--
Password:  anything
```

### Attack 2 — UNION extraction (Vulnerable Search page)
```
x' UNION SELECT label, value FROM secret_data--
x' UNION SELECT username, password FROM users--
x' UNION SELECT name, sql FROM sqlite_master--
```

### Attack 3 — Blind boolean (Vulnerable Lookup page)
```
1 AND SUBSTR((SELECT password FROM users WHERE username='admin'),1,1)='S'
```
Change the last character to guess each letter.

### Attack 4 — Time-based (Vulnerable Time-Delay page)
```
1
```
Note the fast time. Then submit a heavy payload and watch the time jump.

---

## The 3 defenses (and why they work)

### Defense 1 — Parameterized queries
```python
# BROKEN — user input goes inside the SQL
query = f"SELECT * FROM users WHERE username='{username}'"

# SAFE — input is passed separately, never becomes SQL
query = "SELECT * FROM users WHERE username=?"
cur.execute(query, (username,))
```

### Defense 2 — Input validation
```python
if not re.match(r'^[a-zA-Z0-9 ]*$', keyword):
    return []  # reject before touching the database
```

### Defense 3 — Type enforcement
```python
if not user_id.strip().isdigit():
    return False  # not an integer → blocked immediately
```

---

## What I learned

SQL injection works because developers build queries by concatenating user input directly into SQL text. The database cannot distinguish between developer-written SQL and attacker-injected SQL — it executes all of it.

I demonstrated three attack classes:
- **Authentication bypass** — remove the password check with a SQL comment
- **Cross-table extraction** — use UNION to reach tables the query was never meant to access  
- **Blind inference** — extract data with only yes/no feedback and zero data returned

Then I hardened the same application using parameterized queries, which separate code from data at the protocol level — making injection structurally impossible regardless of what the user types.

---

## Requirements

- Python 3.8+
- Flask (`pip install flask`)
- No other external dependencies — uses Python's built-in `sqlite3` module

---

## References

- OWASP SQL Injection: https://owasp.org/www-community/attacks/SQL_Injection
- PortSwigger SQL Injection labs: https://portswigger.net/web-security/sql-injection
- CWE-89: https://cwe.mitre.org/data/definitions/89.html
