import sqlite3

def runSqliteSample():
	# インメモリデータベースに接続します
	connection = sqlite3.connect(":memory:")
	cursor = connection.cursor()

	# テーブルを作成します
	cursor.execute("""
		CREATE TABLE users (
			id INTEGER PRIMARY KEY AUTOINCREMENT,
			name TEXT NOT NULL,
			email TEXT UNIQUE NOT NULL
		)
	""")

	# データを挿入します
	usersData = [
		("Alice", "alice@example.com"),
		("Bob", "bob@example.com")
	]
	cursor.executemany("INSERT INTO users (name, email) VALUES (?, ?)", usersData)
	connection.commit()

	# データを検索します
	cursor.execute("SELECT id, name, email FROM users")
	rows = cursor.fetchall()
	for row in rows:
		print(f"ID: {row[0]}, Name: {row[1]}, Email: {row[2]}")

	connection.close()

if __name__ == "__main__":
	runSqliteSample()
