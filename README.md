# Week 29 Knowledge Workflow Assistant

A local engineering prototype for a policy-question workflow: three dependent evidence steps, a review gate, and a persisted checkpoint. **The bundled company, policies, employees, and expenses are synthetic fixtures, not a real Product B client project.** No customer deployment or customer acceptance is claimed.

## Run locally

Use Python 3.12 or newer. From PowerShell:

```powershell
$env:WORKFLOW_HMAC_KEY = (python -c "import secrets; print(secrets.token_hex(32))")
.\run.ps1
```

Keep `WORKFLOW_HMAC_KEY` in a secret manager or protected environment setting outside the database directory. The application refuses to start without a valid 32-byte (64 hexadecimal character) key. Do not commit the key or place it beside the database. Restarting requires the same key; losing it makes existing signed records unreadable. The server prints transient local demo access tokens at startup; do not expose this development server to an untrusted network.

Open http://127.0.0.1:8029 and provide the user token for workflow creation and the reviewer token for approval/rejection. **Every `/api/*` route, including GET `/api/flows` and GET `/api/knowledge`, requires a valid `Authorization: Bearer …` token.** The root HTML page is public and contains no workflow data. The local demo uses in-memory tokens, not production identity management.

## Security and integrity boundaries

- API requests require bearer authentication. POST requests also enforce the local Host/Origin boundary, JSON content type, a body-size limit, and object-shaped JSON.
- Reviewer decisions are approve or reject. Reviewer edits to the machine-generated answer/conclusion are disabled in both the HTTP interface and workflow service. This does not replace independent authorization, separation of duties, or a production review system.
- HMAC detects changes made without the externally provisioned key. It is **not tamper-proof audit**: a host administrator or attacker controlling the application process, key source, or secret manager can forge records. Production requires a separately controlled key service, append-only/externally retained audit logs, access monitoring, backup/restore procedures, and key rotation.
- The included records are examples and must not be used for real financial or personnel decisions.

## Tests

```powershell
python -m unittest -v
python -m unittest -v test_api
python evaluate.py
```

`test_api.py` starts the actual HTTP server on an ephemeral loopback port and checks unauthenticated/invalid-token GETs, invalid Origin, malformed JSON, oversized body, unsupported content type, and an authenticated happy path. Workflow tests exercise state-machine behavior and integrity checks. Tests use an explicitly configured test-only key.

## Evidence and open acceptance items

See [the engineering report](Week29_Engineering/REPORT.md). It distinguishes automated developer verification from customer acceptance. This repository has no identified real customer, customer-provided requirements, or signed/attributed acceptance record. Those items cannot be truthfully manufactured from the synthetic demo; a customer sponsor must provide them before a real-client requirement can be marked complete.
