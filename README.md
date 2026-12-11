# Week 29 Knowledge Workflow Assistant

A local engineering prototype with a three-step evidence workflow and review checkpoint. Its approval-before-publication scope is mapped to the public human review request in [openai/openai-agents-python Issue #378](https://github.com/openai/openai-agents-python/issues/378); the source and implementation limits are documented in [the requirement mapping](Week29_Engineering/PUBLIC_REQUIREMENT.md). **The bundled company, employee, expense, and policy data are synthetic fixtures, not a real Product B client project.** No customer deployment or customer acceptance is claimed.

## Run locally

Python 3.12 or newer is required. Set a randomly generated secret key in your environment before starting the server; keep it in a secret manager or protected environment setting outside the database directory.

```powershell
$env:WORKFLOW_HMAC_KEY = (python -c "import secrets; print(secrets.token_hex(32))")
.\Week29_Engineering\run.ps1
```

The key must be 32 bytes encoded as 64 hexadecimal characters. The application refuses to start without it. Restart with the same key; losing it makes existing signed records unreadable. Never commit or store the key alongside SQLite.

The server prints local demo access tokens at startup. Open `http://127.0.0.1:8029`, use the user token for workflow creation and the reviewer token for approval/rejection. **Every `/api/*` route, including GET `/api/flows` and GET `/api/knowledge`, requires `Authorization: Bearer <token>`.** Ordinary users can read only workflows they created and cannot resume another actor's workflow; reviewers and admins can read and resume all workflows. Knowledge inventory reads are limited to reviewers and admins. The root HTML shell is public and contains no workflow data. This local demo uses in-memory tokens, not production identity management; do not expose it to an untrusted network.

## Security and integrity limits

- POST endpoints enforce a local Host/Origin boundary, JSON content type, declared body length and a 16 KiB maximum, complete body reads, valid JSON, and object payload shape.
- Before review, the UI shows the proposed conclusion and an expandable evidence chain with source, version, effective date, and excerpt. Reviewers may approve or reject the machine-generated conclusion, but cannot edit its wording or verdict. Review is still not a substitute for verified identities, separation of duties, or production authorization.
- HMAC detects database changes made without the externally provisioned key. This is **not tamper-proof audit**: a host administrator or attacker controlling the application process or secret source can forge records. Production needs independent key custody (for example KMS/HSM), immutable remote audit retention, monitoring, rotation, and recovery controls.
- Bundled records are synthetic and must not be used for actual financial or personnel decisions.

## Tests

From `Week29_Engineering`:

```powershell
$env:WORKFLOW_HMAC_KEY = '1111111111111111111111111111111111111111111111111111111111111111'
python -m unittest -v
python evaluate.py
```

`test_api.py` starts the actual HTTP handler on loopback and exercises unauthenticated and bad-token GETs, owner-scoped workflow reads, reviewer/admin access, knowledge-inventory role restrictions, cross-owner resume denial, untrusted Origin, malformed JSON, oversized and truncated bodies, unsupported content type, authenticated workflow creation, and blocked reviewer edits. These tests are developer verification, not customer acceptance or an external security audit.

## Acceptance status

See [the engineering report](Week29_Engineering/REPORT.md) and the [blank client acceptance packet template](Week29_Engineering/CLIENT_ACCEPTANCE_PACKET_TEMPLATE.md). The repository does not identify a real client or include client-run acceptance evidence. Those external requirements remain open; they cannot be truthfully closed by inventing a customer, signature, or test result.
