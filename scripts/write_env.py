"""Escribe .env con la URL del stage y el SHA."""
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[1]


def out(*cmd):
    return subprocess.check_output(cmd, cwd=root, text=True).strip()


url = out("terraform", "-chdir=infra", "output", "-raw", "api_url_interna")
sha = out("git", "rev-parse", "--short", "HEAD")
(root / ".env").write_text(f"API_BASE_URL={url}\nGIT_SHA={sha}\n", encoding="ascii")
print(url, sha)