#!/bin/bash
# History of Architecture 2 - Review Site: local static server
cd "$(dirname "$0")" || exit 1
if command -v python3 >/dev/null 2>&1; then
  ( sleep 1; open "http://localhost:8000/" ) &
  echo "Serving at http://localhost:8000/  (Ctrl+C to stop)"
  python3 -m http.server 8000
else
  echo "python3 not found - opening index.html directly."
  open index.html
fi
