import sqlite3
import json
from uuid import uuid4
from contextlib import contextmanager

from .config import DATABASE_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS sessions (
  session_id TEXT PRIMARY KEY, title TEXT NOT NULL DEFAULT 'New chat',
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
);
CREATE TABLE IF NOT EXISTS messages (
  message_id INTEGER PRIMARY KEY AUTOINCREMENT,
  session_id TEXT NOT NULL REFERENCES sessions(session_id) ON DELETE CASCADE,
  role TEXT NOT NULL CHECK(role IN ('user','assistant')), content TEXT NOT NULL,
  latency_ms INTEGER, tokens_used INTEGER,
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
);
CREATE INDEX IF NOT EXISTS idx_messages_session ON messages(session_id, message_id);
CREATE TABLE IF NOT EXISTS feedback (
  feedback_id INTEGER PRIMARY KEY AUTOINCREMENT,
  message_id INTEGER NOT NULL REFERENCES messages(message_id) ON DELETE CASCADE,
  rating INTEGER NOT NULL CHECK(rating IN (-1,1)),
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
);
CREATE TABLE IF NOT EXISTS test_results (
  test_id INTEGER PRIMARY KEY AUTOINCREMENT, query TEXT NOT NULL, expected TEXT NOT NULL,
  actual TEXT NOT NULL, correct INTEGER NOT NULL CHECK(correct IN (0,1)), latency_ms INTEGER,
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
);
CREATE TABLE IF NOT EXISTS bookmarks (
  bookmark_id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, content TEXT NOT NULL,
  source TEXT NOT NULL DEFAULT 'answer', content_hash TEXT NOT NULL UNIQUE,
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
);
CREATE INDEX IF NOT EXISTS idx_bookmarks_created ON bookmarks(created_at DESC);
CREATE TABLE IF NOT EXISTS shared_documents (
  document_id INTEGER PRIMARY KEY AUTOINCREMENT,
  filename TEXT NOT NULL,
  media_type TEXT NOT NULL,
  extracted_text TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
);
CREATE INDEX IF NOT EXISTS idx_shared_documents_created ON shared_documents(created_at DESC);
CREATE TABLE IF NOT EXISTS flashcard_sets (
  set_id TEXT PRIMARY KEY, title TEXT NOT NULL, topic TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
);
CREATE TABLE IF NOT EXISTS flashcards (
  card_id INTEGER PRIMARY KEY AUTOINCREMENT, set_id TEXT NOT NULL REFERENCES flashcard_sets(set_id) ON DELETE CASCADE,
  question TEXT NOT NULL, answer TEXT NOT NULL, position INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_flashcards_set ON flashcards(set_id, position);
CREATE TABLE IF NOT EXISTS practice_quizzes (
  quiz_id TEXT PRIMARY KEY, subject TEXT NOT NULL DEFAULT '', topics_json TEXT NOT NULL, difficulty TEXT NOT NULL,
  question_count INTEGER NOT NULL, created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
);
CREATE TABLE IF NOT EXISTS practice_questions (
  question_id INTEGER PRIMARY KEY AUTOINCREMENT, quiz_id TEXT NOT NULL REFERENCES practice_quizzes(quiz_id) ON DELETE CASCADE,
  question TEXT NOT NULL, options_json TEXT NOT NULL, answer TEXT NOT NULL, explanation TEXT NOT NULL, position INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_practice_questions_quiz ON practice_questions(quiz_id, position);
CREATE TABLE IF NOT EXISTS practice_answers (
  question_id INTEGER PRIMARY KEY REFERENCES practice_questions(question_id) ON DELETE CASCADE,
  choice TEXT NOT NULL, is_correct INTEGER NOT NULL CHECK(is_correct IN (0,1)),
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
);
"""

@contextmanager
def connection():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def initialize_database():
    with connection() as db:
        db.executescript(SCHEMA)
        columns = {row["name"] for row in db.execute("PRAGMA table_info(sessions)")}
        if "title" not in columns:
            db.execute("ALTER TABLE sessions ADD COLUMN title TEXT NOT NULL DEFAULT 'New chat'")
        quiz_columns = {row["name"] for row in db.execute("PRAGMA table_info(practice_quizzes)")}
        if "subject" not in quiz_columns:
            db.execute("ALTER TABLE practice_quizzes ADD COLUMN subject TEXT NOT NULL DEFAULT ''")

def create_session(session_id):
    with connection() as db:
        db.execute("INSERT INTO sessions(session_id) VALUES (?)", (str(session_id),))

def add_shared_document(filename, media_type, extracted_text):
    with connection() as db:
        cur = db.execute("INSERT INTO shared_documents(filename,media_type,extracted_text) VALUES (?,?,?)",
                         (filename, media_type, extracted_text))
        return cur.lastrowid

def list_shared_documents():
    with connection() as db:
        return [dict(row) for row in db.execute(
            "SELECT document_id,filename,media_type,length(extracted_text) AS character_count,created_at "
            "FROM shared_documents ORDER BY created_at DESC,document_id DESC")]

def shared_document_text():
    try:
        with connection() as db:
            return [dict(row) for row in db.execute(
                "SELECT document_id,filename,extracted_text FROM shared_documents "
                "ORDER BY created_at DESC,document_id DESC")]
    except sqlite3.OperationalError as exc:
        if "no such table: shared_documents" in str(exc):
            return []
        raise

def delete_shared_document(document_id):
    with connection() as db:
        cur = db.execute("DELETE FROM shared_documents WHERE document_id=?", (document_id,))
        return cur.rowcount > 0

def list_sessions(search="", limit=100):
    pattern = f"%{search.strip()}%"
    with connection() as db:
        return [dict(row) for row in db.execute(
            "SELECT s.session_id AS id, CASE WHEN s.title='New chat' THEN COALESCE( "
            "(SELECT substr(content,1,80) FROM messages m WHERE m.session_id=s.session_id AND m.role='user' ORDER BY message_id LIMIT 1), s.title) ELSE s.title END AS title, s.created_at, "
            "COALESCE((SELECT MAX(created_at) FROM messages m WHERE m.session_id=s.session_id),s.created_at) AS last_activity_at, "
            "(SELECT content FROM messages m WHERE m.session_id=s.session_id AND m.role='user' ORDER BY message_id LIMIT 1) AS preview "
            "FROM sessions s WHERE (?='' OR s.title LIKE ? OR EXISTS "
            "(SELECT 1 FROM messages m WHERE m.session_id=s.session_id AND m.content LIKE ?)) "
            "ORDER BY last_activity_at DESC LIMIT ?", (search.strip(), pattern, pattern, limit)
        )]

def rename_session(session_id, title):
    with connection() as db:
        cur = db.execute("UPDATE sessions SET title=? WHERE session_id=?", (title, str(session_id)))
        return cur.rowcount > 0

def delete_session(session_id):
    with connection() as db:
        cur = db.execute("DELETE FROM sessions WHERE session_id=?", (str(session_id),))
        return cur.rowcount > 0

def update_session_title_from_message(session_id, message):
    title = " ".join(message.split())[:80] or "New chat"
    with connection() as db:
        db.execute("UPDATE sessions SET title=? WHERE session_id=? AND title='New chat'", (title, str(session_id)))

def session_exists(session_id):
    with connection() as db:
        return db.execute("SELECT 1 FROM sessions WHERE session_id=?", (str(session_id),)).fetchone() is not None

def save_message(session_id, role, content, latency_ms=None, tokens_used=None):
    with connection() as db:
        cur = db.execute("INSERT INTO messages(session_id,role,content,latency_ms,tokens_used) VALUES (?,?,?,?,?)",
                         (str(session_id), role, content, latency_ms, tokens_used))
        return cur.lastrowid

def history(session_id):
    with connection() as db:
        return [dict(row) for row in db.execute("SELECT message_id,role,content,latency_ms,tokens_used,created_at FROM messages WHERE session_id=? ORDER BY message_id", (str(session_id),))]

def recent_messages(session_id, limit):
    with connection() as db:
        rows = db.execute("SELECT role,content FROM messages WHERE session_id=? ORDER BY message_id DESC LIMIT ?", (str(session_id), limit)).fetchall()
        return [dict(row) for row in reversed(rows)]

def add_feedback(message_id, rating):
    with connection() as db:
        row = db.execute("SELECT role FROM messages WHERE message_id=?", (message_id,)).fetchone()
        if not row or row["role"] != "assistant":
            return False
        db.execute("INSERT INTO feedback(message_id,rating) VALUES (?,?)", (message_id, rating))
        return True

def create_bookmark(title, content, source):
    import hashlib
    digest = hashlib.sha256(content.strip().encode("utf-8")).hexdigest()
    with connection() as db:
        db.execute("INSERT OR IGNORE INTO bookmarks(title,content,source,content_hash) VALUES (?,?,?,?)",
                   (title, content, source, digest))
        return dict(db.execute("SELECT * FROM bookmarks WHERE content_hash=?", (digest,)).fetchone())

def list_bookmarks(search="", limit=100):
    pattern = f"%{search.strip()}%"
    with connection() as db:
        return [dict(row) for row in db.execute(
            "SELECT bookmark_id,title,content,source,created_at FROM bookmarks "
            "WHERE ?='' OR title LIKE ? OR content LIKE ? ORDER BY created_at DESC LIMIT ?",
            (search.strip(), pattern, pattern, limit)
        )]

def delete_bookmark(bookmark_id):
    with connection() as db:
        cur = db.execute("DELETE FROM bookmarks WHERE bookmark_id=?", (bookmark_id,))
        return cur.rowcount > 0

def save_flashcard_set(title, topic, cards):
    set_id = str(uuid4())
    with connection() as db:
        db.execute("INSERT INTO flashcard_sets(set_id,title,topic) VALUES (?,?,?)", (set_id, title, topic))
        db.executemany("INSERT INTO flashcards(set_id,question,answer,position) VALUES (?,?,?,?)",
                       [(set_id, card["question"].strip(), card["answer"].strip(), i) for i, card in enumerate(cards)])
        return set_id

def list_flashcard_sets(search="", limit=100):
    pattern = f"%{search.strip()}%"
    with connection() as db:
        return [dict(row) for row in db.execute(
            "SELECT s.set_id,s.title,s.topic,s.created_at,COUNT(c.card_id) AS card_count "
            "FROM flashcard_sets s LEFT JOIN flashcards c ON c.set_id=s.set_id "
            "WHERE ?='' OR s.title LIKE ? OR s.topic LIKE ? GROUP BY s.set_id ORDER BY s.created_at DESC LIMIT ?",
            (search.strip(), pattern, pattern, limit)
        )]

def get_flashcard_set(set_id):
    with connection() as db:
        row = db.execute("SELECT * FROM flashcard_sets WHERE set_id=?", (set_id,)).fetchone()
        if not row:
            return None
        result = dict(row)
        result["cards"] = [dict(card) for card in db.execute(
            "SELECT card_id,question,answer,position FROM flashcards WHERE set_id=? ORDER BY position", (set_id,))]
        return result

def delete_flashcard_set(set_id):
    with connection() as db:
        cur = db.execute("DELETE FROM flashcard_sets WHERE set_id=?", (set_id,))
        return cur.rowcount > 0

def create_practice_quiz(topics, difficulty, questions, subject=""):
    quiz_id = str(uuid4())
    with connection() as db:
        db.execute("INSERT INTO practice_quizzes(quiz_id,subject,topics_json,difficulty,question_count) VALUES (?,?,?,?,?)",
                   (quiz_id, subject, json.dumps(topics), difficulty, len(questions)))
        db.executemany(
            "INSERT INTO practice_questions(quiz_id,question,options_json,answer,explanation,position) VALUES (?,?,?,?,?,?)",
            [(quiz_id, item["question"], json.dumps(item["options"]), item["answer"], item["explanation"], i)
             for i, item in enumerate(questions)]
        )
    return quiz_id

def get_practice_quiz(quiz_id):
    with connection() as db:
        quiz = db.execute("SELECT * FROM practice_quizzes WHERE quiz_id=?", (quiz_id,)).fetchone()
        if not quiz:
            return None
        result = dict(quiz)
        result["topics"] = json.loads(result.pop("topics_json"))
        result["questions"] = []
        rows = db.execute(
            "SELECT q.question_id,q.question,q.options_json,q.position,a.choice,a.is_correct, "
            "CASE WHEN a.question_id IS NOT NULL THEN q.answer END AS correct_answer, "
            "CASE WHEN a.question_id IS NOT NULL THEN q.explanation END AS explanation "
            "FROM practice_questions q LEFT JOIN practice_answers a ON a.question_id=q.question_id "
            "WHERE q.quiz_id=? ORDER BY q.position", (quiz_id,)
        )
        for row in rows:
            item = dict(row)
            item["options"] = json.loads(item.pop("options_json"))
            item["answered"] = item["choice"] is not None
            result["questions"].append(item)
        return result

def submit_practice_answer(quiz_id, question_id, choice):
    with connection() as db:
        question = db.execute(
            "SELECT answer,explanation,options_json FROM practice_questions WHERE quiz_id=? AND question_id=?",
            (quiz_id, question_id)
        ).fetchone()
        if not question:
            return None
        previous = db.execute("SELECT choice,is_correct FROM practice_answers WHERE question_id=?", (question_id,)).fetchone()
        if previous:
            return {"already_answered": True, "choice": previous["choice"], "is_correct": bool(previous["is_correct"]),
                    "correct_answer": question["answer"], "explanation": question["explanation"]}
        if choice not in json.loads(question["options_json"]):
            return {"invalid_choice": True}
        correct = choice == question["answer"]
        db.execute("INSERT INTO practice_answers(question_id,choice,is_correct) VALUES (?,?,?)",
                   (question_id, choice, int(correct)))
        return {"is_correct": correct, "correct_answer": question["answer"], "explanation": question["explanation"]}

def practice_progress():
    with connection() as db:
        row = db.execute(
            "SELECT COUNT(*) AS attempted, COALESCE(SUM(is_correct),0) AS correct "
            "FROM practice_answers"
        ).fetchone()
        attempted, correct = row["attempted"], row["correct"]
        return {"attempted": attempted, "correct": correct, "incorrect": attempted-correct,
                "accuracy": round(correct * 100 / attempted) if attempted else None}
