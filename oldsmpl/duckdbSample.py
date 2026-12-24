import duckdb

def runDuckdbSample():
	# インメモリデータベースに接続します
	connection = duckdb.connect(database=":memory:")

	# テーブルを作成してデータを挿入します
	connection.execute("""
		CREATE TABLE items (
			id INTEGER,
			name VARCHAR,
			price DOUBLE
		)
	""")

	connection.execute("INSERT INTO items VALUES (1, 'Laptop', 1200.00), (2, 'Phone', 800.00)")

	# データを検索します
	result = connection.execute("SELECT * FROM items WHERE price < 1000.00").fetchall()
	for row in result:
		print(f"ID: {row[0]}, Name: {row[1]}, Price: {row[2]}")

	# DuckDBの特徴である、Pythonリストからの直接クエリも例示します
	sampleList = [
		{"name": "Tablet", "price": 400.00},
		{"name": "Monitor", "price": 300.00}
	]
	# Pythonオブジェクトから直接クエリを実行
	resultFromList = duckdb.query("SELECT name, price FROM sampleList WHERE price < 350.00").fetchall()
	print("Query from Python List:")
	for row in resultFromList:
		print(f"Name: {row[0]}, Price: {row[1]}")

	connection.close()

if __name__ == "__main__":
	runDuckdbSample()
