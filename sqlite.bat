@echo off
if "%~1"=="" (py bin/dbcli.py sqlite :memory: & exit /b)
py bin/dbcli.py sqlite %*
