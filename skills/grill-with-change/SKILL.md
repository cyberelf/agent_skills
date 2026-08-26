---
name: grill-with-change
description: Stress-test and refine an OpenSpec change through a structured, phase-gated grilling session. Use when the user wants Codex to interrogate, complete, or improve an existing or planned OpenSpec change, maintain a visible problem panorama and decision ledger, resolve unclear requirements and design decisions one question at a time, and batch-write only confirmed decisions into proposal.md, design.md, specs, and tasks.md.
---

Use domain-aware grilling: challenge terminology against existing context docs
and code, sharpen fuzzy language, and probe boundaries with concrete scenarios.
Do not inherit inline `CONTEXT.md` or ADR write-back behavior from other grilling
workflows; this skill edits only the target change's OpenSpec artifacts.

Interview the user relentlessly until the change is coherent across requirements, design, specification deltas, and implementation tasks. Walk the decision tree one branch at a time. Resolve dependencies between decisions before moving on. Discuss and record decisions throughout a phase, then batch the formal artifact write-back only when that phase closes.

Treat decision fidelity as a hard requirement. Do not promote an assistant
recommendation, inferred detail, tentative agreement, or deferred topic into a
normative artifact. The final change must tell the same story the user actually
confirmed, including exclusions and unresolved questions.

Ask exactly one user-facing question at a time and wait for the answer before continuing. If a structured user-input tool is available, use it; otherwise ask the question in plain text. Include a recommended answer whenever the decision is not obvious.

Do not implement application code while using this skill. Edit OpenSpec artifacts only.

If the user asks a clarifying side question, answer it directly, then return to
the same panorama node unless the answer changes the decision tree. If it does
change the tree, redraw the panorama before the next question.

## Inputs

Accept any of these inputs:

- A change id, such as `add-guard-management-plane`
- A vague reference, such as "this change" or "the current OpenSpec change"
- A design concern, goal, or partial change idea

If the target change is unclear, inspect active changes before asking:

```bash
openspec list --json
```

If exactly one active change exists, use it. If several active changes exist, ask the user which one to grill. If no change exists, ask whether to create a new change or refine a proposed one.

## Inspect First

Before asking product or design questions, inspect what can be discovered locally.

Run:

```bash
openspec status --change "<change-id>" --json
```

Read existing artifacts for the change:

- `openspec/changes/<change-id>/proposal.md`
- `openspec/changes/<change-id>/design.md`
- `openspec/changes/<change-id>/tasks.md`
- `openspec/changes/<change-id>/specs/**/spec.md`

If an expected artifact is missing, get its OpenSpec instructions before creating it:

```bash
openspec instructions <artifact-id> --change "<change-id>" --json
```

Follow returned templates, rules, and context. Do not copy instruction metadata into artifact files.

Also inspect project context that explains the change:

- Existing OpenSpec specs touched by the change
- Project docs or ADRs referenced by the proposal
- Code paths named by tasks or design notes
- Validation commands already used for the affected surfaces

If a question can be answered from these sources, answer it from the sources and continue instead of asking the user.

## Build A Change Map

Create an internal map before grilling:

- Problem statement and desired outcome
- Actors, operators, and affected users
- Scope boundaries and explicit non-goals
- Changed capabilities and requirement deltas
- Concrete scenarios already covered
- Design commitments, alternatives, and trade-offs
- Implementation tasks and validation tasks
- Open questions, contradictions, weak assumptions, and missing failure paths

## Maintain A Decision Ledger

For a multi-turn product-definition session, maintain a concise decision ledger
inside the change, normally `decision-log.md`. Create it before formal artifacts
when the change is only scaffolded; otherwise add it when discussion is likely
to outlive the current turn or when the user asks for explicit traceability.

Classify every material branch as:

- `CONFIRMED`: explicitly accepted by the user, including stated boundaries;
- `DEFERRED`: deliberately postponed and not decided;
- `OPEN`: still under discussion or awaiting evidence;
- `REJECTED` or `SUPERSEDED`: considered but not part of the current product.

For each confirmed decision, record the normalized decision, date or session
marker, important rationale, explicit exclusions, owning phase, and downstream
artifacts that may be affected. Do not store a verbatim transcript, secrets, or
unnecessary personal data.

Apply these rules throughout the session:

- Separate the user's confirmed statement from the assistant's recommendation.
- Treat qualified acceptance such as “mostly agree, except X” as confirmation
  only for the non-excepted items; record X as deferred or open.
- If wording is ambiguous enough to change scope or behavior, ask one focused
  follow-up instead of guessing.
- When the user corrects a decision, mark the old entry superseded and reconcile
  every artifact that inherited it.
- Keep formal artifacts traceable to confirmed ledger entries. Clearly label
  unresolved matters as open questions; never turn them into requirements or
  implementation tasks.
- Keep a downstream-impact queue in the ledger or internal plan. Recording that
  a later artifact may need a change does not authorize editing it early.
- Re-read the ledger before every phase commit and during the final sweep.

Prefer a map that exposes dependency order, not just document order. For
agent-platform workflows, map the full path across client skill, MCP helper,
API validation, persisted state, worker/runtime behavior, readiness or status
query, review or execution gate, UI copy, feedback or handoff evidence, and
regression coverage.

## Maintain A Visible Panorama

Before asking the first design or product question, show the user a compact
problem panorama for the change. Keep it simple enough to scan, but complete
enough that the user can see the remaining discussion space.

The panorama must include:

- Current phase: Requirements, Design, Specs, Tasks, or Final Sweep.
- A compact progress bar or fraction, updated as phases or major branches are
  resolved.
- Major branches still to resolve.
- Current branch and question position.
- Known decisions already confirmed.
- Open or risky areas that may change the map.

Use a low-height ASCII map for the normal view. Node labels should be short.
Show a more detailed explanation only the first time, or when the discussion
tree changes materially. On ordinary turns, show only the compact map and the
current node. Include enough progress signal that the user can tell when the
discussion is likely to finish.

```text
Panorama [██░░░] 2/5
[Req] -> [Design] -> [Specs] -> [Tasks] -> [Sweep]
  ^
  Scope
```

Before each user-facing question, briefly mark where the question sits in the
panorama. After each user answer, update the panorama if the answer changes the
discussion tree, scope, order, or unresolved risks.

After each explicit confirmation, update the decision ledger before advancing
to the next panorama node. Do not propagate the decision into formal artifacts
mid-phase. Add affected artifacts to the downstream-impact queue, then evaluate
the whole queue during the phase-close batch.

Also maintain a tasklist or plan for your own progress. Update it as the
grilling session moves through phases so you do not lose track of unresolved
branches. The plan can be internal tool state, a short visible checklist, or
both. Do not let the plan replace the one-question-at-a-time discipline.

When the user asks "how much remains" or appears lost, show the panorama and the
remaining branches before asking the next question.

Look for these defects:

- Terms used inconsistently between proposal, design, specs, and tasks
- Requirements without observable scenarios
- Scenarios that are not supported by requirements
- Tasks that are not justified by requirements or design
- Design decisions without rationale
- Hidden scope expansion inside tasks
- Missing compatibility, migration, rollback, authorization, or failure behavior
- Missing tests or validation commands for the changed surfaces

For interaction contracts, also look for:

- A capability advertised by skills, UI, docs, or helpers before the downstream
  platform path can complete or actionably reject it
- Matrices used as permissive runtime flags instead of release guidance
- Pseudo-states that represent partial implementation rather than real product
  states
- Diagnostic-only evidence routed through formal production objects
- Failure states that hide who can remediate the issue and whether retry,
  re-upload, review, or downstream execution is required

## Phase Gates And Batched Write-Back

Treat each phase as a small transaction:

1. **Discover:** inspect repository facts and identify the phase's branches.
2. **Discuss:** ask one question at a time; update only the decision ledger,
   panorama, plan, and downstream-impact queue.
3. **Close:** summarize the decisions, exclusions, deferrals, and remaining
   risks for that phase. Ask one focused question to confirm that the phase can
   close. Do not treat silence or moving to another topic as confirmation.
4. **Commit:** after confirmation, re-read the ledger and update the artifacts
   that can now be updated without deciding a later-phase question. Apply those
   updates in one coherent batch.
5. **Validate:** inspect the diff and run the cheapest relevant OpenSpec check.
   Fix transcription or formatting errors without reopening the phase; reopen
   it when the fix would require a new product decision.

An intermediate validation may report missing downstream artifacts or queued
cross-file inconsistencies. Treat those as expected until the relevant phase;
do not create or edit later artifacts merely to make validation green early.

Keep formal artifacts frozen during **Discuss**, even when a decision is already
confirmed. The decision ledger is the working record until **Commit**. This
prevents a partially discussed phase from leaking provisional consequences into
later documents.

Use these batch boundaries:

| Phase closing | Batch-write now | Keep queued |
| --- | --- | --- |
| Requirements | `proposal.md`; affected spec requirements and scenarios directly entailed by confirmed behavior | Design choices and implementation tasks |
| Design | `design.md`; affected specs when the design decision changes observable behavior | Implementation tasks |
| Specs | Affected `specs/<capability>/spec.md` files | Implementation tasks |
| Tasks | `tasks.md` | None |
| Final Sweep | Consistency and transcription fixes only | New product decisions |

A phase commit may update several affected files, including a downstream
artifact when the content is a direct expression of a confirmed decision. It
must not choose an architecture, behavior, or implementation detail reserved
for later discussion. Carry those unresolved effects in the downstream-impact
queue. If a later phase exposes a missing or changed upstream decision, pause
the later phase, reopen the upstream phase, confirm it, commit its coordinated
batch, and then resume. Do not silently repair upstream intent from a downstream
phase.

If the user explicitly asks to write an artifact before phase close, treat that
request as authorization for a provisional snapshot. State that consequence,
label the snapshot as provisional, and reconcile it at the normal phase commit.

## Grilling Order

### 1. Requirements

Challenge the problem and boundaries first.

Ask about:

- Who the affected user, operator, or system is
- What success looks like
- What behavior changes by default
- What stays backward compatible
- What is explicitly out of scope
- What security, privacy, safety, or governance constraints apply
- What should happen on failure or partial availability

During the phase, record confirmed requirements and likely capability/spec
impacts only in the ledger and downstream-impact queue. Do not edit specs yet.

Close the phase only when the actor, outcome, defaults, scope boundaries,
compatibility, constraints, and important failure behavior are either confirmed
or explicitly deferred without blocking coherence. At phase commit, update
`proposal.md` and all directly affected spec requirements and scenarios in one
batch. Queue design and task implications without resolving them.

### 2. Design

Challenge architecture only after the requirement boundary is clear.

Ask about:

- Ownership and source of truth
- Data flow and control flow
- APIs, schemas, and versioning
- State transitions and persistence
- Authorization, confirmation, and audit requirements
- Failure modes and degraded behavior
- Migration, rollback, and compatibility
- Alternatives rejected and why

For workflows that cross agents and platform runtime, ask which boundary owns
truth and which boundary owns remediation. Split states or references when that
distinction changes the correct user action. For example, do not collapse an
ingest failure that requires re-upload with a downstream materialization failure
that requires mapping, review, or worker remediation.

During the phase, record confirmed design decisions, rationale, trade-offs, and
likely spec/task impacts in the ledger and downstream-impact queue. Do not edit
specs or tasks yet.

Close the phase only when ownership, flows, interfaces, state, authorization,
failure behavior, compatibility, migration, and rollback are resolved where
relevant. At phase commit, update `design.md` and any spec behavior directly
changed by the confirmed design in one batch. Keep task implications queued. If
discussion reveals a requirement change, reopen Requirements instead of folding
it into Design.

### 3. Specs

Validate every changed capability.

For each capability:

- Make requirement names precise and behavior-oriented
- Ensure each requirement has observable scenarios
- Add negative, conflict, and degraded-path scenarios where correctness depends on them
- Keep specs focused on what the system SHALL do, not implementation steps
- Create missing capability spec files only after checking OpenSpec instructions

Resolve queued spec impacts against the committed Requirements and Design
artifacts. Close the phase only when every changed requirement has observable
coverage and conflicts or degraded paths are addressed where material. At phase
commit, update all affected capability specs in one batch. If a spec question
changes product scope or architecture, reopen the owning upstream phase.

### 4. Tasks

Finalize tasks after proposal, design, and specs are coherent.

Ensure `tasks.md`:

- Covers every confirmed requirement and scenario that needs implementation
- Orders dependencies clearly
- Includes schema or contract work before consumers
- Includes tests for new behavior, negative paths, and degraded states
- Includes documentation or migration work when needed
- Includes validation commands for the changed surfaces
- Avoids implementation work outside confirmed scope
- Names known residual code, skill, docs, or copy locations when a sweep has
  found them, so implementation does not rely on memory

Resolve queued task impacts only after proposal, design, and specs are
committed. Close the phase when every implementation-relevant requirement has
work and validation coverage, dependency order is explicit, and no task expands
scope. Then update `tasks.md` once.

## Question Discipline

Ask one focused question at a time.

Every question should include:

- The decision that needs confirmation
- Why it matters
- A recommended answer first when a recommendation is defensible
- Concrete alternatives when useful

Prefer this shape:

```text
Which component should own desired guard configuration revisions? This matters because it determines conflict handling and source-of-truth semantics.

Recommended: The guard manager owns desired revisions; defenders own effective validation.
Alternatives: Defenders own both desired and effective revisions; gateway owns desired revisions and pushes them to defenders.
```

Do not ask questions that local inspection can answer. Do not ask several branches in one message.

## Write-Back Rules

Before writing, distinguish three sources:

1. user-confirmed decisions, which may become normative;
2. repository facts, which may constrain the design but do not prove product
   intent;
3. assistant recommendations or inferences, which remain proposals until the
   user confirms them.

Write only the first source as a product decision. Use the second as factual
context with evidence. Keep the third in the ledger as `OPEN` or in an explicit
alternatives/open-questions section.

Use this mapping when queuing and committing confirmed decisions:

| Decision or finding | Primary artifact |
| --- | --- |
| Problem, why, outcome, impact, scope, non-goals | `proposal.md` |
| Ownership, architecture, interface choice, rationale, alternatives, migration, rollback | `design.md` |
| Required observable behavior | `specs/<capability>/spec.md` |
| Implementation, tests, docs, migration, validation | `tasks.md` |

Confirmation makes a decision eligible for the current phase's coordinated
batch commit; it does not trigger an immediate formal write. Apply it to every
artifact where it can be expressed without inventing an unconfirmed downstream
decision. If the user defers an answer, record it in the ledger. Put it into a
formal open-questions section only during a phase commit and only when preserving
it there helps downstream readers without making the artifact appear coherent
when it is blocked.

After each phase commit, check the diff against the ledger, mark applied queue
entries resolved, add any newly discovered downstream impacts, and verify that
no unconfirmed behavior appeared during paraphrase. Do not resolve cross-surface
impacts early merely to make all files temporarily agree; they become consistent
as their owning phases commit.

## Final Sweep

Before finishing:

1. Confirm that every phase is closed and its downstream-impact queue is empty,
   then re-read the decision ledger and every changed artifact.
2. Confirm every normative artifact statement is supported by a confirmed
   decision or an established repository invariant, and that proposal, design,
   specs, and tasks tell the same story without silently resolving open items.
3. Run targeted searches for deprecated terms, pseudo-states, removed tools, or
   advertised capabilities that should no longer appear.
4. Run:

   ```bash
   openspec validate "<change-id>"
   openspec status --change "<change-id>"
   ```

5. Fix OpenSpec artifact issues and validate again.

Finish with a concise summary:

- Change id and location
- Artifacts updated
- Key decisions confirmed
- Remaining open questions, if any
- Validation result

Do not call the grilling session complete while unresolved questions still block coherent OpenSpec artifacts.
