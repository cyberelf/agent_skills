---
name: grill-with-change
description: Refine an OpenSpec change when the user requests discussion or a material unresolved decision prevents progress. Ask about one independent tradeoff at a time, preserve decisions across sessions, and write confirmed outcomes by phase. Skip routine execution of an approved plan.
---

Use the repository's OpenSpec workflow and applicable approval rules. Work
only on the target change's artifacts. Leave application code, tests,
CONTEXT.md and ADRs to their owners. Answer side questions directly, then
resume the active topic unless the answer changes its premises.

## Before asking

1. Inspect local specs, contracts, code and available evidence. Resolve facts
   yourself. If missing evidence could alter a decision, state the specific
   gap and seek only what cannot be verified independently.
2. Reuse applicable approvals and decisions with their scope and source.
   Choose and check delegated implementation details within those bounds.
   Distinguish derived choices from user approvals. Never silently extend a
   decision to new product behavior, permissions, failure cases or acceptance
   criteria. Respect mandatory selection, review and sign-off gates.
3. Ask about one independent tradeoff and wait. Explain consequences and
   recommend an answer when justified. Combine scenarios governed by the same
   principle. Separate independently selectable exceptions. No question quota.
   Only confirmed commitments become normative. Proposals stay `OPEN`.

For example, ask whether the first of two conflicting operations should
continue while the other is rejected in either direction. Preserve both
directions as separate scenarios and verification tasks. If only one
direction is approved, leave the other open. Recovery after disconnect
may need its own decision.

## Locate And Inspect The Change

Accept a change id, a reference such as "this change," or a partial change idea.
If the target is unclear, run:

```bash
openspec list --json
```

Use the only active change automatically. If several exist, ask which one; if
none exist, ask whether to create a change or refine a proposal.

Before grilling, run:

```bash
openspec status --change "<change-id>" --json
```

Read the actual schema, existing artifacts, referenced docs, relevant main
specs, named code paths and validation commands. Derive phase order from
artifact dependencies. Refresh status after each write. Inspect instructions
for each applicable artifact before preparing it:

```bash
openspec instructions <artifact-id> --change "<change-id>" --json
```

Honor custom gates. For example, when a technology selection requires
explicit approval, compare alternatives and obtain approval of the specific
choice before writing the selection record or starting dependent design.
An artifact's existence or ready status is insufficient evidence of approval.

Do not copy instruction metadata into artifacts.

## Working State

Maintain three views of the same discussion:

- **Change map:** outcome, actors, scope and non-goals, capability deltas,
  scenarios, design commitments, tasks, validation, contradictions, and risks.
- **Panorama:** show the current topic, completed topics, uncovered scope
  and blockers before the first question. Keep subsequent updates compact,
  showing what changed. Redraw when the decision tree changes materially.
- **Decision ledger:** confirmed, deferred, open, rejected, and superseded
  branches. For sessions likely to span turns, persist it as
  `decision-log.md` inside the change.

For each material decision, record its normalized meaning, rationale when
important, exclusions, phase, and affected artifacts. Qualified acceptance
confirms only the accepted portion. When corrected, mark the old decision
`SUPERSEDED` and reconcile anything that inherited it.

On resume, reconcile the existing ledger, approvals, artifacts and actual
status. Restore the active branch and pending impacts without restarting
closed topics. Reopen only when new evidence or changed premises affect an
earlier decision. State what changed, preserve the old record, and check
dependent specs, design and tasks for stale assumptions. Use the existing
ledger or plan for these impacts. Tracking them never authorizes early writes.

## Phase Transaction

For each applicable phase in scope:

1. **Discover:** inspect evidence and map the phase's branches.
2. **Discuss:** apply the question filter above; update only the map, panorama,
   ledger, plan, and impact queue. Keep formal artifacts frozen.
3. **Close:** summarize confirmed decisions, exclusions, deferrals, and risks;
   reuse explicit closure for the same scope. If still needed, ask once
   for phase closure. Never infer it from silence or a topic change.
4. **Commit:** re-read the ledger and batch-write each eligible artifact that
   can express the confirmed decisions without inventing a later decision.
5. **Validate:** inspect the diff and run the cheapest relevant OpenSpec check.

Intermediate validation may
report missing downstream artifacts or queued inconsistencies; do not update
later content merely to make validation green early.

Pause only work that depends on a missing decision or permission. Continue
independent authorized work. Resolve changed upstream decisions before
resuming dependent phases. Fix transcription and formatting errors directly.

If the user explicitly requests an early artifact write, treat it as a
provisional snapshot, label it accordingly, and reconcile it at phase close.

## Phase Guide

Use these roles as a checklist where applicable. The active schema determines
order and artifact paths. Respect phase boundaries and queue downstream
impacts until their prerequisites are met.

| Phase | Resolve | Batch-write at close |
| --- | --- | --- |
| Requirements | Actor, outcome, defaults, scope/non-goals, compatibility, constraints, important failure behavior | `proposal.md` and directly entailed spec requirements/scenarios; queue design and task impacts |
| Design | Ownership/source of truth, flows, interfaces/versioning, state, authorization/audit, failure/degraded behavior, migration/rollback, alternatives | `design.md` and specs whose observable behavior changed; queue task impacts |
| Specs | Precise behavioral requirements with observable positive, negative, conflict, and degraded scenarios where material | All affected `specs/<capability>/spec.md` files |
| Tasks | Dependency-ordered implementation, tests, docs, migration, and validation work justified by committed artifacts | `tasks.md` |
| Final Sweep | Cross-artifact fidelity and consistency; no new product decisions | Consistency and transcription fixes only |

Specs describe what the system shall do, not implementation. Tasks must cover
confirmed behavior without expanding scope. Create missing capability specs
only after reading their OpenSpec instructions.

For changes spanning agents and platform runtime, read
[references/interaction-contracts.md](references/interaction-contracts.md)
before completing Design.

## Commit Fidelity

At each phase commit:

- Apply confirmed decisions wherever they can be expressed without resolving an
  unconfirmed downstream choice.
- Keep deferred or proposed content in the ledger unless an explicit formal
  open-questions section helps readers without disguising a blocker.
- Compare the diff with the ledger, reject added behavior, mark applied impacts
  resolved, and queue newly discovered impacts.

## Final Validation

Before declaring the entire change ready:

1. Confirm all applicable phases are closed and the impact queue is empty.
2. Re-read the ledger and every artifact. Check terminology, requirement and
   scenario alignment, design rationale, task justification, compatibility,
   migration, rollback, authorization, failure behavior, and validation.
3. Search for deprecated terms, pseudo-states, removed tools, or stale
   capability claims.
4. Run, fix artifact issues, and run again:

   ```bash
   openspec validate "<change-id>"
   openspec status --change "<change-id>"
   ```

## Return to the caller

At the requested boundary, report the change, confirmed scope, artifacts
written, checks and results, blockers with decision owners, and what can
continue. For partial work, identify pending phases and avoid claiming full
readiness. For discussion alone, stop here. Otherwise return control to the
calling workflow to continue already authorized work without asking twice.
This skill grants no implementation, merge or release authority.

Do not declare completion while an open question blocks coherent artifacts.
