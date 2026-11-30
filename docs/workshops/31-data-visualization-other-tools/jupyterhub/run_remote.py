"""Run the lexical-decision analysis on the UoC JupyterHub and fetch the figure.

The token is read from ``JUPYTERHUB_TOKEN`` or from ``%TEMP%/jh-token.txt``.
It is never printed.

    python jupyterhub/run_remote.py

What it does:

1. checks the hub identity and the running server;
2. lists the available kernels;
3. uploads ``data/lexdec.csv``;
4. starts a Python kernel and executes a short analysis over the websocket;
5. downloads ``rt-by-frequency.png`` into ``jupyterhub/output/``.

This is a connectivity and environment test, not the workshop demo.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

import websocket

HUB = "https://uni-koeln.jupyterhub.nrw"
USER = "jschepen@uni-koeln.de"
SERVER = f"{HUB}/user/{USER}"
HERE = Path(__file__).resolve().parent
WORKSHOP = HERE.parent
OUT = HERE / "output"


def get_token() -> str:
    token = os.environ.get("JUPYTERHUB_TOKEN")
    if token:
        return token.strip()
    candidate = Path(tempfile.gettempdir()) / "jh-token.txt"
    if candidate.exists():
        return candidate.read_text(encoding="utf-8").strip()
    sys.exit(
        "No token. Set JUPYTERHUB_TOKEN or write the token to "
        f"{candidate} (see jupyterhub/README.md)."
    )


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


def upload_text(name: str, text: str) -> None:
    call(
        f"{SERVER}/api/contents/{urllib.parse.quote(name)}",
        "PUT",
        {"type": "file", "format": "text", "content": text},
    )


def download(name: str, target: Path) -> None:
    status, model = call(
        f"{SERVER}/api/contents/{urllib.parse.quote(name)}?content=1"
    )
    content = model["content"]
    if model.get("format") == "base64":
        target.write_bytes(base64.b64decode(content))
    else:
        target.write_text(content, encoding="utf-8")


def execute(kernel_id: str, code: str) -> str:
    user_path = urllib.parse.quote(USER, safe="")
    ws_url = (
        f"wss://uni-koeln.jupyterhub.nrw/user/{user_path}/api/kernels/"
        f"{kernel_id}/channels?token={urllib.parse.quote(TOKEN)}"
    )
    ws = websocket.create_connection(ws_url, timeout=60, origin=HUB)
    session = str(uuid.uuid4())
    message = {
        "header": {
            "msg_id": str(uuid.uuid4()),
            "username": "workshop",
            "session": session,
            "msg_type": "execute_request",
            "version": "5.3",
        },
        "parent_header": {},
        "metadata": {},
        "content": {
            "code": code,
            "silent": False,
            "store_history": True,
            "user_expressions": {},
            "allow_stdin": False,
            "stop_on_error": True,
        },
        "channel": "shell",
    }
    ws.send(json.dumps(message))

    chunks: list[str] = []
    replied = False
    while True:
        reply = json.loads(ws.recv())
        msg_type = reply["header"]["msg_type"]
        content = reply.get("content", {})
        if msg_type == "stream":
            chunks.append(content.get("text", ""))
        elif msg_type == "execute_result":
            chunks.append(content.get("data", {}).get("text/plain", ""))
        elif msg_type == "display_data":
            chunks.append(content.get("data", {}).get("text/plain", ""))
        elif msg_type == "error":
            chunks.append("\n".join(content.get("traceback", [])))
        elif msg_type == "execute_reply":
            replied = True
        elif msg_type == "status" and content.get("execution_state") == "idle":
            if replied:
                break
    ws.close()
    return "".join(chunks)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--execute",
        action="store_true",
        help="also start a kernel and try the websocket (needs a browser OIDC session)",
    )
    args = parser.parse_args()

    print("1. hub identity")
    _, me = call(f"{HUB}/hub/api/user")
    print(f"   {me.get('name')} ({me.get('kind')})")

    print("2. server")
    _, user = call(f"{HUB}/hub/api/users/{urllib.parse.quote(USER)}")
    for name, server in user.get("servers", {}).items():
        print(f"   server '{name}': ready={server.get('ready')}")

    status, state = call(f"{SERVER}/api/status")
    print(f"   /api/status -> {status}, started={state.get('started')}")

    print("3. kernels")
    _, specs = call(f"{SERVER}/api/kernelspecs")
    print("   " + ", ".join(sorted(specs.get("kernelspecs", {}))))

    print("4. upload data")
    upload_text("lexdec.csv", (WORKSHOP / "data" / "lexdec.csv").read_text())
    print("   lexdec.csv")

    code = """
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

df = pd.read_csv("lexdec.csv")
df["RT_ms"] = np.exp(df["RT"])

fig, ax = plt.subplots(figsize=(8.4, 4.2), dpi=150)
ax.scatter(df["Frequency"], df["RT_ms"], s=10, alpha=0.35, color="#005176", linewidths=0)
med = df.groupby("Frequency")["RT_ms"].median()
ax.plot(med.index, med.values, color="#ea564f", linewidth=2)
ax.set_xlabel("log word frequency")
ax.set_ylabel("RT (ms)")
ax.set_ylim(300, 1400)
ax.set_title(f"{len(df):,} trials, median {df['RT_ms'].median():.0f} ms",
             loc="left", fontweight="bold", color="#005176")
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", color="#e5e5e5")
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig("rt-by-frequency.png")

versions = {}
for name in ("plotly", "bokeh", "panel", "ipywidgets"):
    try:
        module = __import__(name)
        versions[name] = getattr(module, "__version__", "unknown")
    except Exception:
        versions[name] = "not installed"
print("python", sys.version.split()[0])
print("pandas", pd.__version__, "| numpy", np.__version__)
for name, version in versions.items():
    print(name, version)
print("rows", len(df), "median_rt", round(float(df["RT_ms"].median()), 1))
"""

    if not args.execute:
        print("5. kernel skipped (pass --execute to try the websocket)")
        return

    print("5. kernel")
    _, kernel = call(f"{SERVER}/api/kernels", "POST", {"name": "python3"})
    kernel_id = kernel["id"]
    print(f"   {kernel_id}")
    try:
        output = execute(kernel_id, code)
        print(output.strip())
        OUT.mkdir(exist_ok=True)
        download("rt-by-frequency.png", OUT / "rt-by-frequency.png")
        print(f"   wrote {OUT / 'rt-by-frequency.png'}")
    except Exception as error:  # noqa: BLE001
        print(f"   websocket not usable from here: {type(error).__name__}: {error}")
        print("   open the notebook in the browser instead")
    finally:
        call(f"{SERVER}/api/kernels/{kernel_id}", "DELETE")


if __name__ == "__main__":
    main()
