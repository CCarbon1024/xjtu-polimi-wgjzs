@echo off
cd /d "%~dp0"
set "PY="
where py >nul 2>nul && set "PY=py"
if not defined PY (
  where python >nul 2>nul && set "PY=python"
)
if not defined PY goto fallback
echo.
echo   History of Architecture 2 - Review Site
echo   Serving at http://localhost:8000/
echo   Press Ctrl+C to stop.
echo.
start "" "http://localhost:8000/"
%PY% -m http.server 8000
goto :eof

:fallback
echo Python not found - opening index.html directly in your browser.
start "" "%~dp0index.html"
