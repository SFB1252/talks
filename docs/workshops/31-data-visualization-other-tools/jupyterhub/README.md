# JupyterHub.nrw trial (University of Cologne)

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
