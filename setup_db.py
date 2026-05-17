"""
setup_db.py  —  Run this FIRST every time you reset the lab.
Creates lab.db with users, products, secret_data tables.
"""
import sqlite3, os

DB = "lab.db"

def setup():
    if os.path.exists(DB):
        os.remove(DB)
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("""CREATE TABLE users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL)""")
    c.executemany("INSERT INTO users(username,password,role) VALUES(?,?,?)",[
        ("admin","Sup3rS3cr3t!","admin"),
        ("alice","alice1234","user"),
        ("bob","bobpass99","user"),
    ])

    c.execute("""CREATE TABLE products(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        price REAL NOT NULL)""")
    c.executemany("INSERT INTO products(name,price) VALUES(?,?)",[
        ("Laptop",999.99),("Headphones",49.99),
        ("USB Hub",19.99),("Webcam",79.99),
    ])

    c.execute("""CREATE TABLE secret_data(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        label TEXT NOT NULL,
        value TEXT NOT NULL)""")
    c.executemany("INSERT INTO secret_data(label,value) VALUES(?,?)",[
        ("API_KEY","sk-prod-abc123xyz"),
        ("BACKUP_SERVER","192.168.1.100"),
        ("ENCRYPTION_KEY","aes256-key-DO-NOT-SHARE"),
    ])

    conn.commit()
    conn.close()
    print("[+] lab.db created — users / products / secret_data")
    print("[+] Credentials: admin/Sup3rS3cr3t!  alice/alice1234  bob/bobpass99")

if __name__ == "__main__":
    setup()
