"""Print the nbgitpuller link that gives every participant their own copy.

    python jupyterhub/make_link.py                  # UoC hub
    python jupyterhub/make_link.py uni-muenster     # another member hub
    python jupyterhub/make_link.py --markdown       # snippet for index.md

The link is built from the repository, branch and notebook path below; change
those constants, not the URL. Opening it logs the participant in through their
own institution and pulls this repository into *their* home directory, so
nothing from the author's server is involved. Re-opening the link later fetches
updates and keeps the participant's edits.
"""

from __future__ import annotations

import argparse
import urllib.parse

REPO = "https://github.com/SFB1252/talks"
BRANCH = "main"
# Path inside the repository. nbgitpuller clones the whole repository into
# ~/talks/ and then opens this file.
NOTEBOOK = (
    "docs/workshops/31-data-visualization-other-tools/jupyterhub/lexdec-explorer.ipynb"
)
DEFAULT_HUB = "uni-koeln"


def link(hub: str = DEFAULT_HUB) -> str:
    """Return the user-redirect URL for one institution's hub."""
    repo_dir = REPO.rstrip("/").rsplit("/", 1)[-1]
    query = urllib.parse.urlencode(
        {
            "repo": REPO,
            "branch": BRANCH,
            "urlpath": f"lab/tree/{repo_dir}/{NOTEBOOK}",
        },
        quote_via=urllib.parse.quote,
        safe="",
    )
    return f"https://{hub}.jupyterhub.nrw/hub/user-redirect/git-pull?{query}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "hub",
        nargs="?",
        default=DEFAULT_HUB,
        help=f"institution subdomain, e.g. {DEFAULT_HUB} (default) or uni-muenster",
    )
    parser.add_argument(
        "--markdown",
        action="store_true",
        help="print a Markdown link instead of a bare URL",
    )
    parser.add_argument(
        "--label",
        default="the analysis notebook",
        help="link text for --markdown",
    )
    args = parser.parse_args()

    url = link(args.hub)
    print(f"[{args.label}]({url})" if args.markdown else url)


if __name__ == "__main__":
    main()
