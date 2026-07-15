from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
import sqlite3
import string
import random
import os

app = FastAPI()

DB_PATH = "urls.db"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS urls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            short_code TEXT UNIQUE NOT NULL,
            original_url TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    conn.close()


def generate_code(length=6):
    chars = string.ascii_letters + string.digits
    return "".join(random.choices(chars, k=length))


init_db()


@app.post("/shorten")
def shorten_url(url: str):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT short_code FROM urls WHERE original_url = ?", (url,))
    existing = cursor.fetchone()
    if existing:
        conn.close()
        return {"short_url": f"http://localhost:8001/{existing['short_code']}", "code": existing["short_code"]}

    code = generate_code()
    while True:
        cursor.execute("SELECT id FROM urls WHERE short_code = ?", (code,))
        if not cursor.fetchone():
            break
        code = generate_code()

    cursor.execute(
        "INSERT INTO urls (short_code, original_url) VALUES (?, ?)", (code, url)
    )
    conn.commit()
    conn.close()

    return {"short_url": f"http://localhost:8001/{code}", "code": code}


@app.get("/{code}")
def redirect_url(code: str):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT original_url FROM urls WHERE short_code = ?", (code,))
    result = cursor.fetchone()
    conn.close()

    if not result:
        raise HTTPException(status_code=404, detail="URL not found")

    return RedirectResponse(url=result["original_url"])


@app.get("/stats/{code}")
def get_stats(code: str):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT original_url, created_at FROM urls WHERE short_code = ?", (code,)
    )
    result = cursor.fetchone()
    conn.close()

    if not result:
        raise HTTPException(status_code=404, detail="URL not found")

    return {
        "code": code,
        "original_url": result["original_url"],
        "created_at": result["created_at"],
    }
