"""Upload lexdec-explorer.ipynb to the UoC JupyterHub server.

    python jupyterhub/upload_notebook.py

Token: JUPYTERHUB_TOKEN or %TEMP%/jh-token.txt. The notebook and the CSV are
uploaded to the user's server; the command prints the URL to open.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
USER = "jschepen@uni-koeln.de"
SERVER = f"https://uni-koeln.jupyterhub.nrw/user/{USER}"


def get_token() -> str:
    token = os.environ.get("JUPYTERHUB_TOKEN")
    if token:
        return token.strip()
    candidate = Path(tempfile.gettempdir()) / "jh-token.txt"
    if candidate.exists():
        return candidate.read_text(encoding="utf-8").strip()
    sys.exit("No token: set JUPYTERHUB_TOKEN or write %TEMP%/jh-token.txt")


TOKEN = get_token()


def call(url: str, method: str = "GET", payload: dict | None = None):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(url, data=data, method=method)
    request.add_header("Authorization", f"token {TOKEN}")
    if data is not None:
        request.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read()
            return response.status, json.loads(body) if body else None
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", "replace")[:300]
        raise SystemExit(f"{method} {url} -> {error.code}: {detail}") from error


def upload(name: str, payload: dict) -> None:
    quoted = urllib.parse.quote(name)
    status, model = call(f"{SERVER}/api/contents/{quoted}", "PUT", payload)
    print(f"{status} {model.get('path')} ({model.get('type')})")


def main() -> None:
    notebook = json.loads((HERE / "lexdec-explorer.ipynb").read_text(encoding="utf-8"))
    upload(
        "lexdec-explorer.ipynb",
        {"type": "notebook", "content": notebook},
    )
    for name in ("lexdec.csv", "ohiovowels.csv"):
        upload(
            name,
            {
                "type": "file",
                "format": "text",
                "content": (HERE.parent / "data" / name).read_text(),
            },
        )
    print(
        "Open: "
        f"https://uni-koeln.jupyterhub.nrw/user/{USER}/lab/tree/lexdec-explorer.ipynb"
    )


if __name__ == "__main__":
    main()
