import sqlite3

conn = sqlite3.connect('survey.db')
cursor = conn.cursor()
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print('Tables:', [table[0] for table in tables])

# Check if we have any users
cursor.execute("SELECT COUNT(*) FROM users")
user_count = cursor.fetchone()[0]
print(f'Users count: {user_count}')

conn.close()