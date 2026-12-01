import sqlite3
import os

db_path = os.path.join(os.getcwd(), 'pokemon_app.db')
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute('CREATE TABLE IF NOT EXISTS analytics_events (id INTEGER PRIMARY KEY AUTOINCREMENT, event_type TEXT NOT NULL, page_url TEXT, search_term TEXT, timestamp DATETIME DEFAULT CURRENT_TIMESTAMP, user_id INTEGER, FOREIGN KEY (user_id) REFERENCES users (id))')
conn.commit()

cursor.execute('SELECT name FROM sqlite_master WHERE type=\"table\" AND name=\"analytics_events\"')
result = cursor.fetchone()
print('analytics_events table exists:', result is not None)

conn.close()
"