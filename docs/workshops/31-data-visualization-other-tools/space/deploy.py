"""Upload this folder as a Hugging Face Space.

    python space/deploy.py [repo_id]

Only one dependency is needed here: ``huggingface_hub``. If it is missing from
the current interpreter, the script re-runs itself through ``uv`` (when
available) or tells you which interpreter to install it into.

The token is read from ``HF_TOKEN``, ``%TEMP%/hf-token.txt``, or an unlocked
Bitwarden CLI vault (an item named like ``huggingface``; override the search
with ``HF_BW_ITEM``). It is never printed. The default target is ``jobsch/vis``; change it to your own user or
organisation.

The folder is a complete Gradio Space: ``app.py``, ``requirements.txt``,
``README.md`` (with the Space metadata), and the bundled CSV files.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_hf_api():
    """Import HfApi, borrowing ``uv`` once if this interpreter lacks it."""
    try:
        from huggingface_hub import HfApi

        return HfApi
    except ModuleNotFoundError:
        pass

    uv = shutil.which("uv")
    if uv and not os.environ.get("_SPACE_DEPLOY_UNDER_UV"):
        os.environ["_SPACE_DEPLOY_UNDER_UV"] = "1"
        os.execv(
            uv,
            [uv, "run", "--quiet", "--with", "huggingface_hub",
             sys.executable, str(Path(__file__).resolve()), *sys.argv[1:]],
        )

    sys.exit(
        "huggingface_hub is not installed for this interpreter:\n"
        f"  {sys.executable}\n"
        "Install it with:\n"
        f'  "{sys.executable}" -m pip install huggingface_hub\n'
        "or let uv supply it with:\n"
        "  uv run --with huggingface_hub python space/deploy.py"
    )


HfApi = load_hf_api()


def token_from_bitwarden() -> str | None:
    """Read the token from an unlocked Bitwarden CLI vault, if possible.

    The item is found by name; set ``HF_BW_ITEM`` to search for something other
    than "huggingface". Nothing is printed: the password never leaves memory.
    """
    bw = shutil.which("bw")
    if not bw:
        return None
    try:
        status = subprocess.run([bw, "status"], capture_output=True, text=True,
                                timeout=20)
        if json.loads(status.stdout or "{}").get("status") != "unlocked":
            print('Bitwarden is locked. Unlock it and export the session:\n'
                  "  $env:BW_SESSION = bw unlock --raw",
                  file=sys.stderr)
            return None
        search = os.environ.get("HF_BW_ITEM", "huggingface")
        listing = subprocess.run([bw, "list", "items", "--search", search],
                                 capture_output=True, text=True, timeout=30)
        items = json.loads(listing.stdout or "[]")
    except Exception as exc:  # no vault, no session, bad JSON
        print(f"Could not read Bitwarden: {exc}", file=sys.stderr)
        return None

    def stored_values(item: dict) -> list[tuple[str, str]]:
        """Every plausible secret inside one item, with where it came from."""
        found: list[tuple[str, str]] = []
        login = item.get("login") or {}
        if login.get("password"):
            found.append(("password", login["password"]))
        for field in item.get("fields") or []:
            if field.get("value"):
                found.append((f"field {field.get('name') or '?'}",
                              field["value"]))
        return found

    # A Hugging Face token identifies itself: hf_... A login for the website
    # does not. Prefer the value that looks like a token, then the name that
    # says so, and only then ask the reader to choose.
    candidates = [
        (item.get("name", "?"), source, value.strip())
        for item in items
        for source, value in stored_values(item)
    ]
    tokenish = [c for c in candidates if c[2].startswith("hf_")]
    named = [c for c in tokenish if "token" in c[0].lower()] or tokenish
    if len(named) == 1:
        return named[0][2]
    if len(named) > 1:
        listing_text = ", ".join(f"{name} ({source})" for name, source, _ in named)
        print(f"Several stored values look like tokens: {listing_text}. "
              "Set HF_BW_ITEM to one item.", file=sys.stderr)
        return None

    if candidates:
        names = ", ".join(f"{name} ({source})" for name, source, _ in candidates)
        print(f"No stored value looks like an hf_ token (found: {names}). "
              "Set HF_BW_ITEM to the item that holds the token.", file=sys.stderr)
    return None


def get_token() -> str:
    token = os.environ.get("HF_TOKEN")
    if token:
        return token.strip()
    candidate = Path(tempfile.gettempdir()) / "hf-token.txt"
    if candidate.exists():
        return candidate.read_text(encoding="utf-8").strip()
    from_vault = token_from_bitwarden()
    if from_vault:
        return from_vault.strip()
    sys.exit(
        "No Hugging Face token. Set HF_TOKEN, run `hf auth login`, write the "
        f"token to {candidate}, or keep it in an unlocked Bitwarden item named "
        "like `huggingface` (override with HF_BW_ITEM)."
    )


def main() -> None:
    repo_id = sys.argv[1] if len(sys.argv) > 1 else "jobsch/vis"
    api = HfApi(token=get_token())
    me = api.whoami()
    print(f"Authenticated as {me.get('name')}")

    api.create_repo(
        repo_id=repo_id,
        repo_type="space",
        space_sdk="gradio",
        exist_ok=True,
    )
    api.upload_folder(
        folder_path=str(HERE),
        repo_id=repo_id,
        repo_type="space",
        ignore_patterns=["__pycache__/*", "*.pyc", "deploy.py"],
        commit_message="Figure builder: data in, figure and script out",
    )
    print(f"Uploaded to https://huggingface.co/spaces/{repo_id}")
    print(f"App URL: https://{repo_id.replace('/', '-')}.hf.space")


if __name__ == "__main__":
    main()
