import pyturso
import os

def runTursoSample():
	# Turso Database (sqld) は Rust で再実装されたコアを持ち、
	# リモート接続だけでなく、ローカルでも動作させることが可能です。

	databaseUrl = os.getenv("TURSO_DATABASE_URL")
	authToken = os.getenv("TURSO_AUTH_TOKEN", "")

	if not databaseUrl:
		print("Error: TURSO_DATABASE_URL environment variable is required.")
		return

	print(f"Connecting to Turso Database (Rust-based Engine)")
	print(f"Target URL: {databaseUrl}")

	try:
		# pyturso ライブラリは、URL スキーマによって Rust ベースの 
		# Hrana プロトコル通信とローカルストレージを切り替えます。
		connection = pyturso.connect(databaseUrl, auth_token=authToken)
		cursor = connection.cursor()

		cursor.execute("SELECT \"Running on Turso (Rust-based) Engine\"")
		print("Status:", cursor.fetchone()[0])

		connection.close()
	except Exception as error:
		print(f"Error connecting to Turso Database at {databaseUrl}: {error}")

if __name__ == "__main__":
	runTursoSample()
