@echo off
if "%~1"=="" (py bin/dbcli.py duckdb :memory: & exit /b)
py bin/dbcli.py duckdb %*
