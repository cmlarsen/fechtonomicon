#!/bin/zsh
# Double-click in Finder: starts the pose editor (if it is not running) and opens it in the browser. Close this window to stop it.
cd "${0:A:h}/../.." ; U=http://127.0.0.1:8771/
if curl -s -o /dev/null $U; then open $U; exit; fi
(sleep 4; open $U) & exec .venv/bin/python meyer/editor/server.py
