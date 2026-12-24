import libsql
import os

def runLibsqlCloudSample():
	# libSQLクラウド/リモートサーバーへの接続例です。
	# 汎用的なlibSQLリモートインスタンスへの接続を想定しています。
	databaseUrl = os.getenv("LIBSQL_DATABASE_URL", "libsql://your-remote-instance.com")
	authToken = os.getenv("LIBSQL_AUTH_TOKEN", "")

	print(f"Connecting to libSQL Remote/Cloud Instance")
	print(f"Target URL: {databaseUrl}")

	try:
		connection = libsql.connect(databaseUrl, auth_token=authToken)
		cursor = connection.cursor()

		cursor.execute("SELECT 'Running on libSQL Cloud/Remote Engine'")
		print("Status:", cursor.fetchone()[0])

		connection.close()
	except Exception as error:
		print(f"Error connecting to libSQL Cloud: {error}")

if __name__ == "__main__":
	runLibsqlCloudSample()
