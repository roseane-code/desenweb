import os
import sqlite3

db_path = os.path.join(os.getcwd(), 'pokemon_app.db')
print("Database path:", db_path)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
Tables = cursor.fetchall()
print('Tables:', Tables)
for t in Tables:
    tname = t[0]
    cursor.execute('PRAGMA table_info(' + tname + ')')
    cols = cursor.fetchall()
    print(tname + ' columns:', cols)
conn.close()