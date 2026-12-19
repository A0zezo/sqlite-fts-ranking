"""Full-text search in SQLite with FTS5 and BM25 ranking, next to a LIKE baseline.

The index uses FTS5 with the porter stemmer, so a query for "retrieve" reaches "retrieving". Ranking
comes from the built-in bm25() function, which returns a negative score where lower is better.
User input is tokenised and re-quoted before it reaches MATCH, because FTS5 query syntax treats
characters like quotes, asterisks and hyphens as operators.
"""
from __future__ import annotations

import re
import sqlite3

_TOKEN = re.compile(r"\w+", re.UNICODE)


def connect(path: str = ":memory:") -> sqlite3.Connection:
    connection = sqlite3.connect(path)
    connection.execute(
        "CREATE VIRTUAL TABLE IF NOT EXISTS docs "
        "USING fts5(title, body, tokenize='porter')"
    )
    return connection


def index(connection: sqlite3.Connection, documents) -> int:
    """Insert (title, body) pairs and return how many rows were added."""
    rows = list(documents)
    for row in rows:
        if len(row) != 2:
            raise ValueError("each document must be a (title, body) pair")
    connection.executemany("INSERT INTO docs(title, body) VALUES (?, ?)", rows)
    connection.commit()
    return len(rows)


def _match_expression(query: str) -> str:
    terms = _TOKEN.findall(query)
    return " ".join(f'"{term}"' for term in terms)


def search(connection: sqlite3.Connection, query: str, limit: int = 5):
    """Return [(title, score)] best first, where score is SQLite's bm25 (more negative is better)."""
    if limit < 1:
        raise ValueError("limit must be at least 1")
    expression = _match_expression(query)
    if not expression:
        return []
    cursor = connection.execute(
        "SELECT title, bm25(docs) AS score FROM docs WHERE docs MATCH ? ORDER BY score LIMIT ?",
        (expression, limit),
    )
    return cursor.fetchall()


def like_search(connection: sqlite3.Connection, phrase: str, limit: int = 5):
    """Substring match on title or body: no stemming, no ranking, no term matching."""
    if limit < 1:
        raise ValueError("limit must be at least 1")
    pattern = f"%{phrase}%"
    cursor = connection.execute(
        "SELECT title FROM docs WHERE title LIKE ? OR body LIKE ? LIMIT ?",
        (pattern, pattern, limit),
    )
    return [row[0] for row in cursor.fetchall()]
