# Engineering Report — Knowledge Workflow Prototype

## Scope and client status

This repository is a locally run prototype using synthetic employee, expense, and policy fixtures. It is **not a real Product B client project**. It contains no customer data, customer deployment, or customer acceptance record; a simulated-company demonstration must not be represented as a real client engagement.

The prototype demonstrates a state machine, dependent evidence lookups, versioned SQLite records, a human review checkpoint, and a browser interface. It is not suitable for real financial decisions or enterprise production use.

## API security and automated boundary verification

All `/api/*` routes require a valid Bearer token, including GET `/api/flows` and GET `/api/knowledge`. The public root serves only the UI shell. POST requests validate Host, optional Origin, JSON content type, Content-Length, 16 KiB maximum size, complete body reads, valid JSON, and object payload shape.

The independent `test_api.py` suite starts the real HTTP handler on an ephemeral loopback port and tests missing and invalid credentials, unauthorized GET data reads, untrusted Origin, malformed JSON, oversized/truncated requests, unsupported content type, a valid authenticated workflow request, and attempted reviewer edits. Run `python -m unittest -v test_api` from this directory. This is local automated integration evidence, not an external penetration test or exhaustive proxy/parser fuzzing.

## HMAC trust domain

`WORKFLOW_HMAC_KEY` must be provisioned outside the SQLite directory; the application no longer generates a co-located key file. HMAC verifies record integrity only while the key remains secret. A host/process administrator or anyone who can read or replace the secret can alter data and recompute signatures. This does **not** make the audit tamper-proof. A production system would need independently controlled key custody, immutable remote audit retention, monitoring, key rotation, and tested recovery procedures; these are not implemented here.

## Human review and override

The workflow service and API permit reviewers to approve or reject the exact machine-generated conclusion. They cannot change its wording or conclusion. The approval is bound to the reviewed workflow evidence and revision. This reduces override inconsistency but does not prove source truth or replace enterprise identity, role-separation, or accountability controls.

## Client acceptance — outstanding

No real client or authorized sponsor is identified, and there is no client-run test session or attributable acceptance evidence in this repository. Developer tests and synthetic scenarios do not satisfy customer acceptance. To close this external requirement, the project owner must provide authorized client identification (or an approved anonymized identifier), client-approved criteria, a dated customer-run test protocol/results, defects and resolution status, and acceptance attributable to an authorized representative. Do not fabricate these materials.

## Git history and development evidence

A sparse commit history is a legitimate evidence limitation; commits must not be fabricated or backdated to inflate a count. Future work should be committed in focused changes as it is actually performed. A new commit alone does not establish client provenance or acceptance.

## Reproduction

From `Week29_Engineering`, set a test-only key and run:

```powershell
$env:WORKFLOW_HMAC_KEY = '1111111111111111111111111111111111111111111111111111111111111111'
python -m unittest -v
python evaluate.py
```

Use a separately generated secret for local application runs. All bundled people, transactions, and policy data are synthetic.
