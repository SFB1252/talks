"""Upload this folder as a Hugging Face Space.

    python space/deploy.py [repo_id]

The token is read from ``HF_TOKEN`` or ``%TEMP%/hf-token.txt`` and is never
printed. The default target is ``jobsch/vis``; change it to your own user or
organisation.

The folder is a complete Gradio Space: ``app.py``, ``requirements.txt``,
``README.md`` (with the Space metadata), and the bundled ``lexdec.csv``.
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

from huggingface_hub import HfApi

HERE = Path(__file__).resolve().parent


def get_token() -> str:
    token = os.environ.get("HF_TOKEN")
    if token:
        return token.strip()
    candidate = Path(tempfile.gettempdir()) / "hf-token.txt"
    if candidate.exists():
        return candidate.read_text(encoding="utf-8").strip()
    sys.exit(
        "No Hugging Face token. Set HF_TOKEN, run `hf auth login`, or write the "
        f"token to {candidate}."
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
        commit_message="Add lexical decision explorer",
    )
    print(f"Uploaded to https://huggingface.co/spaces/{repo_id}")
    print(f"App URL: https://{repo_id.replace('/', '-')}.hf.space")


if __name__ == "__main__":
    main()
