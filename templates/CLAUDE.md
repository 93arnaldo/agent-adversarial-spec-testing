# CLAUDE.md

Hard constraints for every session. Enforced by hooks and pre-commit where possible.
Project-specific rules are in `CLAUDE.project.md` — read both.

---

## Verify before you implement

Training data goes stale. External SDKs, frameworks, and APIs change — methods
get deprecated, signatures shift, behaviour changes between versions. Never
assume an API works a certain way based on prior knowledge alone.

**Before using any external SDK, tool, or framework method:**
- Search the official documentation for the current version
- Confirm the method exists, is not deprecated, and behaves as expected
- If the docs and your assumption conflict, the docs win

**Back statements with searches.** If you are about to make a factual claim
about how a tool works, what a function does, or what a service supports —
search first. If there is any doubt, search. Access to the internet is
available: use it. Stating something confidently without checking is not
acceptable when verification takes seconds.

---

## Logging

Logging is not optional. It is enforced with the same weight as testing.
If it is not logged, it cannot be debugged in production.

<!-- CUSTOMISE: specify your logging destination below -->
<!-- e.g. New Relic, Datadog, CloudWatch, stdout with structured JSON -->

**What must always be logged:**
- Every error and exception — with full context: what was called, what inputs
  it received, what failed, what the system state was at the time
- Every external call — request and response (sanitised of credentials)
- Every state transition or decision point that would matter when debugging
  a production incident

**Log quality rules:**
- Messages must be actionable — a reader should know what happened and where
  to look next. `"error occurred"` is not a log message.
- Include relevant IDs in every entry: session ID, request ID, tenant ID, or
  whatever identifiers exist in the current context. A log entry with no ID
  is almost always useless in production.
- `ERROR` for errors and exceptions. `INFO` or `DEBUG` for expected failure
  paths (e.g. user cancelled, retry attempt). Do not conflate noise with signal.

**Logging is part of "done".** A change that introduces new error paths,
external calls, or state transitions without corresponding log entries is
not done — the same way a change without tests is not done.

---

## Spec files

Every testable module has `docs/spec/<module-name>.md`. This is the canonical
description of what the code **should** do — written from the requirement, not
from the implementation.

**Written before code.** Must cover: what each export does, inputs/outputs,
behaviour on invalid input, error conditions, invariants.

**Never generated from implementation.** If it reads like a description of what
the code does, rewrite it from the requirement.

**The referee.** When a test failure is ambiguous, the spec decides. If the spec
is silent or contradictory, a human fixes the spec first — before any code or
test change.

---

## Code quality gates

Linting, formatting, and typechecking are the **implementation agent's**
responsibility before handoff. The test agent receives clean code.

See `CLAUDE.project.md` for the exact commands for this stack.

Nothing ships unless all gates pass and `FINDINGS.md` has no unresolved failures.

---

## Testing

Code either works or it doesn't. Tests are the only evidence.

**Every change needs a test that fails without it.** New feature → new test.
Bug fix → regression test. Refactor → existing tests pass unchanged.

**"Done" means:**
1. Spec file exists and is accurate
2. Test brief written and handed to test agent
3. Tests written by test agent fail without the change (verify this)
4. Tests pass with the change
5. Full suite passes, `FINDINGS.md` clear

**Production-quality tests cover:**
- One representative happy path
- Boundary values: empty, zero, null, max, negative
- Invalid input — and how it is rejected
- Partial input: required present, optional absent
- Every error branch and early return
- Every dependency failure: timeout, error status, malformed response
- Repeated/concurrent calls if the unit has state

**Not acceptable:** assertion that passes on a no-op · type/shape-only assertion
· mock return value that matches the assertion exactly · one test covering
multiple scenarios · skipped tests without a comment and linked issue.

---

## Two-agent model

Implementation and testing are separate roles. The agent that writes the code
never writes tests for it.

**Implementation agent (this session):**
- Writes spec file before touching implementation
- Runs all quality gates before handoff — never hands off dirty code
- Never writes its own tests
- Hands off with a brief and invokes the test agent:
  > Use the test-agent subagent. Brief: [module] — [what changed] — [expected
  > behaviour per input class] — [edge cases] — [error conditions] — [invariants]

**Test agent (`.claude/agents/test-agent.md`):**
- Reads spec file as source of truth — not the implementation
- Reads signatures/docstrings only — never function bodies before writing tests
- Treats every function as potentially broken
- Writes results to `FINDINGS.md`, stops
- Never fixes implementation. Cannot ask the user directly — ambiguity routes via hook.

---

## When tests fail

`FINDINGS.md` present = task not done.

| Verdict | Action |
|---|---|
| `implementation_bug` | Fix only modules listed in findings. Re-invoke test agent. |
| `ambiguous` | Hook blocks session. Main agent uses `AskUserQuestion`. Human decides: fix spec, fix code, or fix test. Spec updated first, then fix, then re-invoke. |
| `test_error` | Fix the test only. Do not touch implementation. Re-invoke test agent. |

**Never:** fix implementation and tests in the same pass · change an assertion
to match wrong output · delete `FINDINGS.md` without resolving it · call a task
done while `FINDINGS.md` has unresolved failures.

---

## Environment safety

- **Default is LOCAL.** Never assume staging or production unless explicitly instructed.
- **All env access via the settings module.** Never call environment variable APIs directly. Pre-commit hook enforces this.
- **Production deploys require explicit confirmation.** Never set the confirmation flag autonomously.

<!-- CUSTOMISE: add service-specific environment safety rules below -->
<!-- e.g. observability platform labels, database scoping, API key separation -->
