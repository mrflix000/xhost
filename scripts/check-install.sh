#!/usr/bin/env bash
set -euo pipefail
python3 --version
python3 -m pip --version
command -v docker >/dev/null && docker version --format '{{.Server.Version}}' || echo 'Docker daemon not detected'
command -v cloudflared >/dev/null && cloudflared --version || echo 'cloudflared not detected'
python3 -m py_compile app.py pasted_script.py ai_repair.py newfile.py
python3 - <<'PY'
from pathlib import Path
required = ['app.py','editor.html','ai_repair.py','newfile.py','requirements-vps.txt']
missing = [x for x in required if not Path(x).is_file()]
if missing:
    raise SystemExit('Missing required project files: ' + ', '.join(missing))
print('Project structure: OK')
PY
