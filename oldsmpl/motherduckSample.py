import duckdb
import os

def runMotherduckSample():
	# MotherDuckへの接続には、環境変数 "MOTHERDUCK_TOKEN" にトークンが必要です
	motherduckToken = os.getenv("MOTHERDUCK_TOKEN")
	if not motherduckToken:
		print("Warning: MOTHERDUCK_TOKEN environment variable is not set.")
		print("Please set MOTHERDUCK_TOKEN to connect to your MotherDuck cloud database.")
		print("Running local mock connection with 'md:' anyway.")

	# 'md:' に接続すると、MotherDuckの認証が試みられます。
	# トークンが環境変数にある場合、自動的にクラウドのデータベースに接続されます。
	connection = duckdb.connect("md:")

	try:
		result = connection.execute("SELECT current_database(), version()").fetchall()
		for row in result:
			print(f"Database: {row[0]}, DuckDB Version: {row[1]}")
	except Exception as error:
		print(f"An error occurred while connecting or querying: {error}")
	finally:
		connection.close()

if __name__ == "__main__":
	runMotherduckSample()
