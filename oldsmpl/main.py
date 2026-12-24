import sys
from sqliteSample import runSqliteSample
from libsqlLocalSample import runLibsqlLocalSample
from libsqlCloudSample import runLibsqlCloudSample
from tursoLocalSample import runTursoLocalSample
from tursoCloudSample import runTursoCloudSample
from duckdbSample import runDuckdbSample
from motherduckSample import runMotherduckSample

def main():
	print("=== Database Kit Samples ===")
	print("1: SQLite (Original C Implementation)")
	print("2: libSQL (Fork - Local)")
	print("3: libSQL (Fork - Cloud)")
	print("4: Turso (Rust - Local sqld)")
	print("5: Turso (Rust - Cloud)")
	print("6: DuckDB (Analytical)")
	print("7: MotherDuck (DuckDB Cloud)")
	print("8: Run All Local (SQLite, libSQL, DuckDB)")
	print("============================")

	choice = ""
	if 1 < len(sys.argv):
		choice = sys.argv[1]
	else:
		try:
			choice = input("Select a database sample to run (1-8): ").strip()
		except KeyboardInterrupt:
			print("
Cancelled.")
			return

	if choice == "1":
		print("
--- Running SQLite (Original) ---")
		runSqliteSample()
	elif choice == "2":
		print("
--- Running libSQL (Local) ---")
		runLibsqlLocalSample()
	elif choice == "3":
		print("
--- Running libSQL (Cloud) ---")
		runLibsqlCloudSample()
	elif choice == "4":
		print("
--- Running Turso (Local) ---")
		runTursoLocalSample()
	elif choice == "5":
		print("
--- Running Turso (Cloud) ---")
		runTursoCloudSample()
	elif choice == "6":
		print("
--- Running DuckDB ---")
		runDuckdbSample()
	elif choice == "7":
		print("
--- Running MotherDuck ---")
		runMotherduckSample()
	elif choice == "8":
		print("
--- Running All Local Samples ---")
		runSqliteSample()
		runLibsqlLocalSample()
		runDuckdbSample()
	else:
		print("Invalid choice.")

if __name__ == "__main__":
	main()
