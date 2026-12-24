import pyturso
import os

def runTursoCloudSample():
	# Turso Cloud への接続例です。
	# 環境変数から URL とトークンを取得します。
	databaseUrl = os.getenv("TURSO_DATABASE_URL")
	authToken = os.getenv("TURSO_AUTH_TOKEN")

	if not databaseUrl or not authToken:
		print("Error: TURSO_DATABASE_URL and TURSO_AUTH_TOKEN environment variables are required.")
		return

	print(f"Connecting to Turso Cloud (Rust-based Engine)")
	print(f"Target URL: {databaseUrl}")

	try:
		connection = pyturso.connect(databaseUrl, auth_token=authToken)
		cursor = connection.cursor()

		cursor.execute("SELECT 'Running on Turso Cloud Engine'")
		print("Status:", cursor.fetchone()[0])

		connection.close()
	except Exception as error:
		print(f"Error connecting to Turso Cloud: {error}")

if __name__ == "__main__":
	runTursoCloudSample()
