@echo off
if "%~1"=="" (py bin/dbcli.py libsql :memory: & exit /b)
py bin/dbcli.py libsql %*
