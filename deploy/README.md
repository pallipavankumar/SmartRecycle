# Standalone Android scanning, without the laptop or Docker

**Paused alternative:** the current Android build is explicitly USB-only.
These hosting instructions are reference material; they do not describe its
active connection mode. Native URL selection would need changing before a
future hosted deployment could be used.

For a zero-payment-card budget, see [the checked free-hosting options](FREE_HOSTING.md).
Student credit or an institution-provided host may be suitable; no eligible
account or live cloud deployment has been confirmed yet.

Status: the app supports an authenticated HTTPS backend. **No cloud server is
provisioned by this project.** Setting an address does not create a server.
The installed Android app can run the material guides and quiz offline. New
photo analysis, chat and Blender generation require internet and this service.

```text
Android app ── Wi-Fi / mobile data ── HTTPS server
                                      ├─ FastAPI → AI providers (private keys)
                                      └─ isolated Blender → stored GLB
```

A laptop tunnel or a home Wi-Fi IP still depends on that laptop staying on.
For independent use, run this backend on a separate, always-on host. The current
worker uses Windows AppContainer; this deployment therefore uses a Windows host,
not a Linux-only web hosting plan. Docker and Unity are not used. A starting
capacity to benchmark is 4 vCPU / 8 GB RAM with persistent storage; each Blender
job has a 2 GB cap and there are two workers. This is not a measured capacity
guarantee. Run the isolation/export probes on the chosen Windows installation
before exposing the service. A free static web host cannot run this worker.

## 1. Prepare the separate Windows host

Use a supported Windows installation with Python 3.11+ x64 and outbound HTTPS
access to your AI providers and the Blender download mirror. Copy the project
to a private folder, for example `C:\SmartRecycle`. Do not place it under a web
server's public files directory. No Node or Android Studio is needed on this host.

From that folder in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
.\.venv\Scripts\python.exe -m backend.install_blender
# Only if backend/.env does not exist yet:
Copy-Item backend/.env.example backend/.env
```

Edit `backend/.env` locally to configure your provider keys, preserving any
existing configuration. Then enable authenticated hosting:

```powershell
.\.venv\Scripts\python.exe -m backend.configure_remote
.\.venv\Scripts\python.exe -m backend.smoke_blender
.\.venv\Scripts\python.exe -m backend.smoke_isolation
.\.venv\Scripts\python.exe -m unittest backend.test_pipeline backend.test_ai_client backend.test_access -v
.\.venv\Scripts\python.exe -m uvicorn backend.server:app --host 127.0.0.1 --port 8000 --no-access-log
```

The configuration helper generates a random `SERVER_ACCESS_TOKEN`, enables
`REMOTE_MODE=1`, and preserves provider settings. It does not print the code or
provider keys. Read the app access code locally when provisioning the phone.
Remote mode refuses to start without a sufficiently long, separate access code.
Provider keys must stay on this server. Do not put them in any `VITE_*` value.

This is a **private instance**, with a shared notebook for devices holding its
access code. It is not a public, multi-tenant student account service. Give the
code only to devices allowed to see this instance's saved discoveries. To revoke
access, replace the code with a fresh random value and restart; reconnect allowed
devices with the new code. Back up `backend/data` securely. Captured photographs
and generated files persist until the operator removes them.

## 2. Add HTTPS and keep the service running

Create a DNS name you control and point it at the host's public IP. Permit
inbound TCP 80/443 in the host and cloud firewall. Keep port 8000 bound to
`127.0.0.1`; do not open it publicly. Restrict administrative access separately.

Download [Caddy](https://caddyserver.com/download) for Windows and put `caddy.exe`
in `deploy/windows`. Replace `models.example.com` in its `Caddyfile` with your
actual DNS name. Caddy provisions and renews public HTTPS certificates when DNS
and ports are correctly configured; see the official
[HTTPS setup](https://caddyserver.com/docs/quick-starts/https).

Test the reverse proxy in another terminal:

```powershell
.\deploy\windows\caddy.exe validate --config deploy/windows/Caddyfile --adapter caddyfile
.\deploy\windows\caddy.exe run --config deploy/windows/Caddyfile --adapter caddyfile
```

Check `https://YOUR-DOMAIN/api/health` from a different network. It must report
`apiVersion: 6`, `generationReady: true`, `authenticationRequired: true`.
An unauthenticated `GET /api/models` must return HTTP 401.

For reboot recovery, the included XML files support
[WinSW](https://github.com/winsw/winsw/releases) service wrappers. Download the
official Windows x64 wrapper, put two copies next to the XML files as
`api-service.exe` and `caddy-service.exe`. Stop the foreground processes before
installing the services. From an administrator PowerShell:

```powershell
.\deploy\windows\api-service.exe install
.\deploy\windows\caddy-service.exe install
.\deploy\windows\api-service.exe start
.\deploy\windows\caddy-service.exe start
```

The wrappers default to the Windows service account; verify Blender export and
isolation again under the actual service identity. The API service forces remote
authentication. It uses one Uvicorn process: multiple processes would break the
current in-memory job queue coordination. Service restart-on-failure and bounded
log rotation are configured. See [Caddy Windows service documentation](https://caddyserver.com/docs/running#windows-service)
and [WinSW configuration](https://github.com/winsw/winsw/blob/v3/docs/xml-config-file.md).

## 3. Update the existing Android app once

On the development PC, after the server is live:

```powershell
npm run android:server -- https://YOUR-DOMAIN
npm run android:sync
npm run android:open
```

`android:server` verifies HTTPS, API compatibility, generation readiness and
authentication before writing the public origin to ignored
`.env.production.local`. It never writes an access code or AI key into the APK.
Run the updated app on the phone through Android Studio. In phone **Settings →
Scan connection**, enter the separate server access code once and tap **Connect
to server**. Alternatively enter the HTTPS address directly there without
rebuilding. Settings tests a new address/code before replacing the saved working
connection. Codes are scoped to their origin, so changing servers does not send
the old server's code to the new one.

Older implicit USB settings are superseded by the bundled online address.
Explicit USB testing remains under **Developer connection**. After installation,
unplug the cable and close the laptop; neither is needed for normal use.

Completed GLBs receive 24-hour signed links so Three.js can fetch them without
putting the access code in asset URLs. Reopening Notebook obtains fresh links.
Raw captures, scripts and environment files are not served. Keep backups of the
server configuration and generated data; moving to a new host does not transfer
the laptop's existing notebook automatically. To retain it, stop both backends,
securely copy the existing `backend/data/<job-id>` folders to the host's data
directory, then restart. Do not copy `server.pid` or local server log files.

## 4. Verify the intended unplugged workflow

1. Turn off the laptop. Leave the separately hosted service running.
2. Use mobile data on the phone, open SmartRecycle and scan a sharp photo.
3. Check that the material explanation appears, then the newly generated GLB.
4. Reopen Notebook, view the saved model, and try another capture/retry.
5. Restart the cloud host and confirm its services recover and saved models stay.
6. Disable internet: Materials and Practice should still work. New AI scans
   cannot run offline under this architecture.

Local automated tests cover URL migration, HTTPS restrictions, authenticated API
requests, Android CORS, signed GLB access/expiry/tampering, and fail-closed hosting
configuration. Public DNS/TLS, service-account execution, and the unplugged phone
workflow require a real host and are not claimed as tested before deployment.
