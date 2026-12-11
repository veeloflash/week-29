# Client acceptance packet — template only

**Status: not executed; not client-approved; not acceptance evidence.** Complete this packet only with an authorized real client or sponsor. Do not identify the public issue author as a client. Do not mark a check passed without dated client-run evidence.

## 1. Client and review record

- Client organization or approved anonymized identifier: `[client to complete]`
- Authorized representative and role: `[client to complete]`
- Representative's authority to accept this work: `[client to complete]`
- Acceptance session date, time, and time zone: `[client to complete]`
- Test environment and application version/commit: `[client to complete]`
- Client-approved requirement or change-request reference: `[client to complete]`
- Public demand reference, if relevant: [openai/openai-agents-python Issue #378](https://github.com/openai/openai-agents-python/issues/378) (public reference only; not a client request or approval)

## 2. Scope for client approval

Proposed scope: a knowledge-workflow prototype pauses before locally publishing a generated conclusion, presents the conclusion and its evidence to a reviewer, records an explicit authorized decision, and publishes only after approval. Rejection ends the run without publication. The prototype does not call an external agent tool, support an alternate action after rejection, provide production identity management, or constitute a production deployment.

- Client accepts this scope for evaluation: `[yes/no; client to complete]`
- Client-required changes or exclusions: `[client to complete]`
- Client-approved acceptance criteria: `[attach or record client-approved criteria here]`

## 3. Client-run acceptance checks

Record one row for each check the client agrees to perform. Attach dated screenshots, exported traces, request/response records, or other evidence with secrets and personal data removed.

| ID | Check | Expected result | Client result | Evidence reference | Defects / notes |
|---|---|---|---|---|---|
| C1 | Submit a supported workflow question. | The workflow reaches `WAITING_APPROVAL`; no publication has occurred. | `[not run]` | `[client to complete]` | `[client to complete]` |
| C2 | Review the pending conclusion and expand its evidence. | The exact proposed conclusion, each evidence hop, source, version, effective date, and excerpt are visible. | `[not run]` | `[client to complete]` | `[client to complete]` |
| C3 | Approve the current review as an authorized reviewer, then resume. | The approval is recorded and bound to the reviewed content; publication occurs after approval. | `[not run]` | `[client to complete]` | `[client to complete]` |
| C4 | Reject the pending review. | The workflow ends rejected and no publication is recorded. Confirm whether terminal rejection meets the client need, since alternate-action recovery is outside the prototype scope. | `[not run]` | `[client to complete]` | `[client to complete]` |
| C5 | Attempt the role/ownership boundary checks required by the client. | A regular user sees only their own workflows and cannot resume another actor's workflow; knowledge inventory is restricted to reviewers/admins. | `[not run]` | `[client to complete]` | `[client to complete]` |
| C6 | Change the knowledge source while review is pending, then resume/review. | Stale evidence/approval is invalidated and the workflow must retrieve current evidence before approval/publication. | `[not run]` | `[client to complete]` | `[client to complete]` |

Add client-specific checks as needed: `[client to complete]`.

## 4. Defects and disposition

| Defect ID | Description | Severity agreed with client | Owner | Resolution / retest evidence | Client disposition |
|---|---|---|---|---|---|
| `[client to complete]` | `[client to complete]` | `[client to complete]` | `[client to complete]` | `[client to complete]` | `[open / accepted / rejected]` |

## 5. Acceptance decision

- Decision: `[accepted / accepted with listed conditions / rejected — client to complete]`
- Conditions or exclusions: `[client to complete]`
- Outstanding defects and agreed follow-up: `[client to complete]`
- Authorized representative name and role: `[client to complete]`
- Dated sign-off or attributable approval record reference: `[client to complete]`

This template becomes evidence only after a real authorized client completes the scope, runs the agreed checks, records results and defects, and provides attributable sign-off. Developer-run automated tests alone do not complete this packet.
