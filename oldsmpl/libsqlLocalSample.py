import libsql
import os

def runLibsqlLocalSample():
	# libSQLはSQLiteの正統なフォークとして、ローカルファイルでの動作を重視します
	databasePath = "libsql_local.db"
	print(f"Running libSQL (SQLite Fork) Local sample using: {databasePath}")

	# ローカル接続（SQLite互換レイヤー）
	connection = libsql.connect(databasePath)
	cursor = connection.cursor()

	# テーブル作成
	cursor.execute("""
		CREATE TABLE IF NOT EXISTS fork_test (
			id INTEGER PRIMARY KEY,
			note TEXT
		)
	""")

	# データ挿入
	cursor.execute("INSERT INTO fork_test (note) VALUES (:note)", {"note": "This is running on libSQL local fork"})
	connection.commit()

	# 検索
	cursor.execute("SELECT * FROM fork_test")
	print(cursor.fetchone())

	connection.close()

if __name__ == "__main__":
	runLibsqlLocalSample()
