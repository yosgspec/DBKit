::SQLite
cmd /c "sqlite mydb sample.sql"
::libSQL
cmd /c "libsql mydb sample.sql"
::DuckDB
cmd /c "duckdb mydb sample.sql"
::libSQL Cloud
cmd /c "libsql mydb sample.sql --cloud --create"
::DuckDB Cloud
cmd /c "duckdb mydb sample.sql --cloud --create"
