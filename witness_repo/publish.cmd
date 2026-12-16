@echo off
rem Rebuild the witness index and publish with JavaScript embedded in uploaded HTML.
rem Usage:  publish.cmd [--dry-run]
setlocal
cd /d "%~dp0"

where uv >nul 2>nul
if errorlevel 1 (
	set "PY=py -3"
) else (
	set "PY=uv run --no-project --python 3.13 python"
)

echo [1/2] Rebuilding witnesses/index.json...
call %PY% add_witness.py --rebuild-index
if errorlevel 1 goto :fail

echo [2/2] Uploading to https://macuyiko.neocities.org/witness-repo/ ...
call %PY% publish.py --inline-script %*
if errorlevel 1 goto :fail

echo Done.
exit /b 0

:fail
echo Publish failed.
exit /b 1
