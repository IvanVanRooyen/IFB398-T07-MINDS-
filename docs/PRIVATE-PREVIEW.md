# Temporary private preview

This profile is for one person's temporary preview through an existing, host-managed Cloudflare Tunnel. It is separate from public-demo/production deployment work. All hostname paths must be protected by a Cloudflare Access application allowing only the intended email address; the application login remains required.

## Cloudflare account setup

1. Confirm the hostname before adding routing. Create a **self-hosted Access application** for that exact hostname and all paths.
2. Add an **Allow** policy whose Include rule is the intended email address. Use an existing identity provider or email one-time PIN. Do not add Everyone or a Bypass policy. Choose a short session duration, such as eight hours.
3. In the existing tunnel, add a published application/public-hostname route for that hostname, service type **HTTP**, target **127.0.0.1:18000** for this server. The tunnel connector must run on the same host as the loopback origin. The original HTTP Host and `X-Forwarded-Proto` headers must be preserved.

Create the Access protection before publishing the hostname. An existing remotely managed tunnel does not require a new tunnel token, router port forward, firewall opening or NixOS rebuild for this route.

## Origin profile

Add the chosen bare DNS hostname to the ignored `.env` file:

```env
PREVIEW_HOSTNAME=minds.ivanvanrooyen.com
WEB_PORT=18000
```

Use strong local secrets/passwords as described in [development setup](DEVELOPMENT.md). Start the origin:

```bash
docker compose -f compose.dev.yml -f compose.preview.yml config --quiet
docker compose -f compose.dev.yml -f compose.preview.yml up --build -d
```

The overlay keeps the loopback-only binding (`WEB_PORT`, default 8000; this server uses 18000 because 8000 is occupied) and private database/cache/storage. It disables debug, accepts only the specified hostname, trusts the HTTPS scheme supplied by the loopback tunnel, enables secure session/CSRF cookies and trusts the precise HTTPS origin for CSRF. The temporary development server's `--insecure` flag serves static files with debug disabled; it does not disable the HTTPS/cookie settings. This is a temporary preview, not the production-server configuration.

The preview's database, cache, web app and report worker use `restart: unless-stopped`, so Docker restarts them after a daemon/host restart or process exit. The migration service remains a one-shot task. Explicitly stopping the stack keeps it stopped until it is started again. Restart policies do not replace health checks, backups or monitoring; a process that stays running but becomes unhealthy still needs investigation.

Seeding is disabled in the HTTPS profile. To initialise synthetic data deliberately, run the local-only seed command in a separate CLI process:

```bash
docker compose -f compose.dev.yml -f compose.preview.yml exec web python manage.py seed_demo --settings=config.dev_settings
```

Log in using a seeded account and the configured demo password, or create a separate private account through the normal administrative setup. Neither demo account is a platform superuser.

## Verify access

A signed-out/incognito request to the hostname should reach the **Cloudflare Access** challenge, not the Django login page. After the permitted identity signs in, the app should show its own login. An identity outside the allowlist must be refused. Test a form save and document download after both logins; this checks the proxy/CSRF and private-file paths.

Do not consider app-side checks proof that the account's Access policy is correct. Verify the edge policy separately before treating the preview as private. No code or tool needs the tunnel token for these account-side route changes.

## Remove temporary access

Remove/disable the hostname route first, then stop the preview stack while retaining its named data volumes:

```bash
docker compose -f compose.dev.yml -f compose.preview.yml down
```

Remove the temporary Access application/DNS entry if no longer needed. Do not remove the existing shared tunnel or its other routes.
