import sqlite3
from datetime import datetime, timedelta
from config import DATA_DIR

class ConversationMemory:
    def __init__(self, db_path=f"{DATA_DIR}/minji_memory.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.cursor().execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                fullname TEXT NOT NULL,
                message TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
            conn.commit()

    def save_message(self, user_id, fullname, message):
        with sqlite3.connect(self.db_path) as conn:
            conn.cursor().execute('''
            INSERT INTO messages (user_id, fullname, message) VALUES (?, ?, ?)
        ''', (user_id, fullname, message))
            conn.commit()

    def get_history(self, user_id, limit=10):
        with sqlite3.connect(self.db_path) as conn:
            c = conn.cursor()
            c.execute('''
            SELECT fullname, message FROM messages
            WHERE user_id = ?
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (user_id, limit))
        rows = c.fetchall()
        return [ {"role": r, "content": m} for r, m in reversed(rows) ]

    def trim_old_messages(self, days=30):
        cutoff = datetime.utcnow() - timedelta(days=days)
        with sqlite3.connect(self.db_path) as conn:
            conn.cursor().execute('''
            DELETE FROM messages WHERE timestamp < ?
        ''', (cutoff.isoformat(),))
            conn.commit()

# Usage Example:
# memory = ConversationMemory()
# memory.save_message("123456", "user", "Hi Minji")
# memory.get_history("123456")