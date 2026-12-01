# JupyterHub.nrw (University of Cologne)

## The link participants use

`make_link.py` prints the nbgitpuller URL:

```powershell
python jupyterhub/make_link.py            # bare URL
python jupyterhub/make_link.py --markdown # snippet for index.md
```

<https://uni-koeln.jupyterhub.nrw/hub/user-redirect/git-pull?repo=https%3A%2F%2Fgithub.com%2FSFB1252%2Ftalks&branch=main&urlpath=lab%2Ftree%2Ftalks%2Fdocs%2Fworkshops%2F31-data-visualization-other-tools%2Fjupyterhub%2Flexdec-explorer.ipynb>

Opening it sends the participant to their own institution's login, clones
`SFB1252/talks` into *their* home directory, and opens
`~/talks/docs/workshops/31-data-visualization-other-tools/jupyterhub/lexdec-explorer.ipynb`.
Re-opening the link later fetches updates and keeps their edits. Nothing from
this machine is copied and nobody needs the token below — the repository has to
be public, because nbgitpuller pulls it anonymously.

Three things to know:

- **The hub host is per institution.** `uni-koeln.jupyterhub.nrw` works,
  `uni-muenster.jupyterhub.nrw` works; `www.jupyterhub.nrw` is the landing page
  and returns 500 on `/hub/...` paths, so the link must carry the subdomain.
  Pass the host with `make_link.py <subdomain>`.
- **Login is the DFN-AAI WAYF,** not a fixed list. The hub redirects to
  `uni-muenster.de/WWW/WAYF`, where you search for your institution
  ("Universität zu Köln" is there) and log in with your own account. The
  nine-university list in the JupyterHub.nrw documentation is about the
  consortium, not about who can authenticate.
- **The clone is 189 MB** (`--depth 1` of this repository; `docs/` holds every
  deck) while the notebook needs 175 KB of it. Budget half a minute in the
  browser, and note that it counts against the 10 GB home quota.

The notebook resolves the CSVs from its own folder or from `../data/`, so it
runs both when pulled with the repository and when uploaded on its own
(`upload_notebook.py`).

## Maintainer notes: the token trial

The UoC endpoint is <https://uni-koeln.jupyterhub.nrw/user/jschepen@uni-koeln.de/lab>.
The hub itself is reachable; the user server returns 403 without a token.

`run_remote.py` checks the identity and server, lists kernels, uploads
`data/lexdec.csv`, runs the analysis in a Python kernel over the websocket, and
downloads `output/rt-by-frequency.png`. It is a connectivity and environment
test, not the workshop demo.

## Token

The token is stored in Bitwarden under `JUPYTERHUB.NRW`. Do **not** commit it.
The script reads `JUPYTERHUB_TOKEN`, or `%TEMP%\jh-token.txt`.

Bitwarden CLI is installed but the vault was locked. Unlock it and write the
token to the temporary file:

```powershell
$env:BW_SESSION = bw unlock --raw
bw get password "JUPYTERHUB.NRW" | Set-Content -NoNewline "$env:TEMP\jh-token.txt"
```

If the item is a secure note rather than a login:

```powershell
(bw get item "JUPYTERHUB.NRW" | ConvertFrom-Json).notes |
  Set-Content -NoNewline "$env:TEMP\jh-token.txt"
```

Then:

```powershell
python jupyterhub/run_remote.py
Remove-Item "$env:TEMP\jh-token.txt"
```

## What works

The hub token authenticates the REST API:

- `/hub/api/user` → `jschepen@uni-koeln.de`
- `/hub/api/users/...` → the server is ready
- `/api/status`, `/api/kernelspecs` → `ir`, `python3`
- `PUT /api/contents/...` → the CSV and notebook upload

The notebook is now on the server:

<https://uni-koeln.jupyterhub.nrw/user/jschepen@uni-koeln.de/lab/tree/lexdec-explorer.ipynb>

## What does not work from here

The kernel **websocket** (`/api/kernels/{id}/channels`) redirects to the OIDC
provider (`auth.k8s.wwu.de`) even with the token in the query or the
`Authorization` header. REST calls accept the hub token; the websocket needs
the browser's OIDC session cookie. So `run_remote.py` can start a kernel but
cannot execute code in it from this machine.

Open the notebook in the browser and run it there. That is the realistic
workflow for this server; automate execution only if the server is configured
to accept tokens on the websocket as well.

## What the script checks

- `hub identity`: your hub user name and kind
- `server`: whether the named server is ready
- `kernels`: the kernelspecs available in the image
- upload of `lexdec.csv`
- `--execute`: kernel creation, the websocket attempt, and kernel deletion;
  the default run stops before this because the websocket needs the browser
  session
