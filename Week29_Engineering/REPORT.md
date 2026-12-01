# Engineering Report — Knowledge Workflow Prototype

## Scope and claims

This repository contains a locally run prototype using synthetic employee, expense, and policy fixtures. It is **not a real Product B client project**. It does not contain customer data, a customer deployment, or a customer acceptance record. Prior language implying a simulated company was the client scenario should be read as a demo fixture only; no real-client requirement is claimed complete.

The prototype demonstrates an explicit workflow state machine, three dependent evidence lookups, versioned SQLite records, a human approve/reject checkpoint, and a small browser interface. It is not suitable for real financial decisions or enterprise production use.

## API security and automated boundary verification

All `/api/*` GET and POST routes require a valid Bearer token. The unauthenticated page shell does not expose flow or knowledge data. POST boundaries validate Host, optional Origin, JSON content type, Content-Length, maximum request size (16 KiB), complete body reads, valid JSON, and object payload shape. The standalone `test_api.py` suite starts the real HTTP handler and sends HTTP requests for missing and bad credentials, untrusted Origin, malformed JSON, oversized bodies, invalid content type, and a valid authenticated workflow request. Run `python -m unittest -v test_api` to reproduce these checks.

These are local integration tests, not an external penetration test or a claim that every possible HTTP parser/proxy edge case has been tested. The developer-generated reports are not customer acceptance evidence.

## HMAC and audit trust domain

The HMAC key is now supplied through `WORKFLOW_HMAC_KEY`; the application no longer creates a key file beside the SQLite database. This narrows accidental co-location but does not make the audit tamper-proof. A process/host administrator or anyone who can read or replace the external secret can alter data and recompute signatures. Production would require independent key custody (for example, KMS/HSM), immutable remote audit retention, monitoring, rotation, and a defined incident/restore process. Those controls are not implemented here.

## Human review

The machine-generated answer is immutable through the workflow service and HTTP API. A reviewer may approve or reject it with a reason; the API does not expose arbitrary wording or conclusion edits. Approval is still not independent proof that the underlying source records are correct. A real deployment needs verified identities, role separation, explicit responsibility, and immutable review evidence.

## Client acceptance — NOT PROVIDED

There is no customer name or authorized sponsor, no customer-run test session, and no customer-signed acceptance evidence in the repository. This is an outstanding external dependency, not something a developer report or synthetic test can substitute for. To close it, the project owner must provide: (1) permission to identify the client or an approved anonymized identifier; (2) customer-approved requirements and acceptance criteria; (3) dated test protocol and environment; (4) customer-run results and defects; and (5) attributable approval by the authorized customer representative. Do not add fabricated names, signatures, or results.

## Git history and development evidence

The previous repository history was sparse. This change adds implementation and test artifacts on a dedicated branch, but commits must represent real work and must not be fabricated or backdated merely to inflate a commit count. A maintainable future history should use focused commits as genuine changes are made. Automated evidence does not establish a customer relationship or acceptance.

## Reproduction

Set a test-only key before running the suite:

```powershell
$env:WORKFLOW_HMAC_KEY = '1111111111111111111111111111111111111111111111111111111111111111'
python -m unittest -v
python evaluate.py
```

Use a separately generated secret for local application runs; never reuse the test key in deployments. The seeded sources and all sample employee/expense data are synthetic. Workflow and browser artifacts, where present, are developer-generated verification only.
