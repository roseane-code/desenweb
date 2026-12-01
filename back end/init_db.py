import sqlite3
conn = sqlite3.connect('back end/pokemon_app.db')
cursor = conn.cursor()

cursor.execute(\"SELECT name FROM sqlite_master WHERE type='table'\")
print('Tables:', cursor.fetchall())

cursor.execute('PRAGMA table_info(teams)')
print('Teams columns:', cursor.fetchall())

conn.close()