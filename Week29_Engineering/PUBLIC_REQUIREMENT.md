# Public requirement and prototype scope

## Source

This prototype is scoped against a public human-in-the-loop request filed in [`openai/openai-agents-python` Issue #378](https://github.com/openai/openai-agents-python/issues/378), “Human Review/Approval Step for Agent Tool Execution.” The request asks for a system-level pause before an action executes, a UI showing the proposed action, explicit accept/reject controls, and a resumable execution path. The issue was opened on 2025-03-28 and closed as **not planned** on 2025-06-16. It is evidence of a published engineering request, not an endorsement, client relationship, or acceptance of this prototype.

## Requirement summary and chosen scope

The prototype applies that request to one bounded action: publishing a knowledge-workflow conclusion. It must pause before publication, show the proposed conclusion and its evidence to a reviewer, require an authorized explicit decision, record the decision, and publish only after approval. Rejection must prevent publication.

| Public-request requirement, scoped to this prototype | Implementation and evidence | Status / boundary |
|---|---|---|
| Pause before the protected action | Workflow reaches `WAITING_APPROVAL` before `PUBLISHING`; `test_happy_path_three_hops` begins from a pending review state. | Implemented for local publication. |
| Show the proposed action to a human | Browser workflow card displays the exact conclusion to be published and an expandable review panel with each retrieval fact, source, version, effective date, and excerpt (`index.html`). The HTTP integration test checks the review-pending response contains all three evidence hops. | Implemented in the local UI and response. |
| Require an explicit, authorized decision | Review API requires a reviewer identity, approve/reject decision, reason, current revision, and bound content; `test_unauthorized_reviewer` and `test_replay_approval` cover denial cases. | Implemented in the prototype identity model. |
| Continue after approval | `resume` continues an approved workflow through publication; `test_happy_path_three_hops` covers completion. | Implemented for the local publish action. |
| Do not execute after rejection | Rejection enters terminal `REJECTED`; `test_human_rejection_terminal` verifies that no published record appears. | Implemented; the rejected run ends. |
| Resume an arbitrary external agent/tool call, or choose another approach after rejection | No external tool/agent execution is integrated, and rejected runs do not branch to an alternate action. | Out of scope; this is a bounded analogue, not a full implementation of Issue #378. |

## Acceptance status

These are developer-defined checks derived from a public request. They are not criteria approved by the issue author or repository maintainers, and they are not client acceptance evidence. The prototype has no identified client, client deployment, client-run test, or attributable customer sign-off. Independent client validation remains outstanding.
