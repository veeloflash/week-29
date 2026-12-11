# Engineering Report — Knowledge Workflow Prototype

## Public engineering demand and client status

This repository is a locally run prototype using synthetic employee, expense, and policy fixtures. Its human-review scope is now explicitly mapped to the public request in [`openai/openai-agents-python` Issue #378](https://github.com/openai/openai-agents-python/issues/378): pause before an action, show the proposed action to a person, collect an accept/reject decision, and resume only after approval. This prototype applies that pattern to local publication of a knowledge-workflow conclusion. The issue is closed as not planned; the mapping does not imply endorsement or acceptance by its author or maintainers. See [the public requirement and implementation mapping](PUBLIC_REQUIREMENT.md).

This is **not a real Product B client project**. It contains no customer data, customer deployment, or customer acceptance record; the public issue is a demand reference, not a client relationship. The prototype demonstrates a state machine, dependent evidence lookups, versioned SQLite records, a human review checkpoint, and a browser interface. It is not suitable for real financial decisions or enterprise production use.

The prototype demonstrates a state machine, dependent evidence lookups, versioned SQLite records, a human review checkpoint, and a browser interface. It is not suitable for real financial decisions or enterprise production use.

## API security and automated boundary verification

All `/api/*` routes require a valid Bearer token, including GET `/api/flows` and GET `/api/knowledge`. Authorization is scoped by role and ownership: a regular user sees only workflows they created and cannot resume another actor's workflow; reviewers and admins can view and resume all workflows; only reviewers and admins can read the knowledge inventory. The public root serves only the UI shell. POST requests validate Host, optional Origin, JSON content type, Content-Length, 16 KiB maximum size, complete body reads, valid JSON, and object payload shape.

The independent `test_api.py` suite starts the real HTTP handler on an ephemeral loopback port and tests missing and invalid credentials, per-owner workflow reads, reviewer/admin broad reads, knowledge-inventory role restrictions, cross-owner resume denial, untrusted Origin, malformed JSON, oversized/truncated requests, unsupported content type, authenticated workflow creation with all three evidence hops, and attempted reviewer edits. Run `python -m unittest -v test_api` from this directory. This is local automated integration evidence, not an external penetration test or exhaustive proxy/parser fuzzing.

## HMAC trust domain

`WORKFLOW_HMAC_KEY` must be provisioned outside the SQLite directory; the application no longer generates a co-located key file. HMAC verifies record integrity only while the key remains secret. A host/process administrator or anyone who can read or replace the secret can alter data and recompute signatures. This does **not** make the audit tamper-proof. A production system would need independently controlled key custody, immutable remote audit retention, monitoring, key rotation, and tested recovery procedures; these are not implemented here.

## Human review and override

The workflow service and API permit reviewers to approve or reject the exact machine-generated conclusion. They cannot change its wording or conclusion. The approval is bound to the reviewed workflow evidence and revision. This reduces override inconsistency but does not prove source truth or replace enterprise identity, role-separation, or accountability controls.

## Client acceptance — outstanding

No real client or authorized sponsor is identified, and there is no client-run test session or attributable acceptance evidence in this repository. Developer tests and synthetic scenarios do not satisfy customer acceptance. To close this external requirement, the project owner must provide authorized client identification (or an approved anonymized identifier), client-approved criteria, a dated customer-run test protocol/results, defects and resolution status, and acceptance attributable to an authorized representative. Do not fabricate these materials.

A [client acceptance packet template](CLIENT_ACCEPTANCE_PACKET_TEMPLATE.md) is provided to make the required external evidence concrete. It is intentionally blank and is not acceptance evidence.

## Git history and development evidence

This checkout preserves the upstream Git history and includes two dated local review commits for the changes made during this review. That improves traceability here, but it does not prove that the submitted ZIP will include Git history or provide a full module-by-module development record. Do not fabricate or backdate commits to inflate a count. A commit alone does not establish client provenance or acceptance.

## Reproduction

From `Week29_Engineering`, set a test-only key and run:

```powershell
$env:WORKFLOW_HMAC_KEY = '1111111111111111111111111111111111111111111111111111111111111111'
python -m unittest -v
python evaluate.py
```

Use a separately generated secret for local application runs. All bundled people, transactions, and policy data are synthetic.
