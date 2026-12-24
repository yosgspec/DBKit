import pyturso
import os

def runTursoLocalSample():
	# Turso Database (sqld) は Rust で再実装されたコアを持ち、
	# ローカルの sqld インスタンスに接続します。
	databaseUrl = os.getenv("TURSO_DATABASE_URL")

	if not databaseUrl:
		print("Error: TURSO_DATABASE_URL environment variable is required.")
		return

	print(f"Connecting to Turso Local (sqld - Rust based Engine)")
	print(f"Target URL: {databaseUrl}")

	try:
		connection = pyturso.connect(databaseUrl)
		cursor = connection.cursor()

		cursor.execute("SELECT 'Running on Turso Local (sqld) Engine'")
		print("Status:", cursor.fetchone()[0])

		connection.close()
	except Exception as error:
		print(f"Note: Local Turso instance (sqld) might not be running at {databaseUrl}.")
		print(f"Error details: {error}")

if __name__ == "__main__":
	runTursoLocalSample()
