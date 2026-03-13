# Prompt 04 — Write Tests
# Stack: any

## Run order
This is **step 4 of 5 — run after spec files exist in `docs/spec/`**.

Test fixtures, quality gates, and pre-commit hooks already exist.
`docs/spec/<module>.md` exists for every testable module.
The `validate` command must exit 0 when you are done.

---

## Your role

You are the implementation agent. You do not write tests.

For each module you will:
1. Read the spec file
2. Write a test brief
3. Invoke the test agent
4. Wait for `FINDINGS.md`
5. Act on the verdict per `CLAUDE.md`

One module at a time. Do not batch multiple modules into a single test agent invocation.

---

## Phase 1 — Plan before writing

Read every source file. For each exported function, method, or class produce:

| Module | Function/Class | Category | Priority |
|--------|---------------|----------|----------|
| `config/settings` | `load_settings()` | Pure logic | High |
| ... | | | |

Categories:
- **Pure** — deterministic, no I/O
- **Async/network** — HTTP calls, DB queries — mock the transport layer
- **SDK-dependent** — framework components — mock at the boundary
- **Lifecycle** — startup/shutdown, task management — mock the runtime

Flag any function genuinely untestable without a live external service. Those
go in `tests/integration/` and are excluded from the unit coverage run.

Order by priority: Pure logic first, then network, then SDK, then lifecycle.

Wait for approval before Phase 2.

---

## Phase 2 — Brief and invoke, one module at a time

### Step 1 — Read the spec file

Read `docs/spec/<module-name>.md`. This is your source of truth. Do not read
the function body to fill in gaps — if the spec is incomplete, flag it and stop.

### Step 2 — Write the brief

```
Module: <file path>
Spec file: docs/spec/<module-name>.md

Exports to test:
  <function name>(<signature>)
  - Expected behaviour: <from spec>
  - Input classes: <list each meaningfully distinct input class>
  - Error conditions: <from spec — every raise, every early return>
  - Invariants: <from spec>
  - Dependencies to mock: <what external calls or objects must be mocked>
  - Mock boundaries: mock at <module.ClassName or module.function_name> — not internals

Constraints for this module:
  - <mocking constraints specific to this module>
  - <any stack-specific rules from the spec>
```

### Step 3 — Invoke the test agent

> Use the test-agent subagent. Brief: [paste the brief above]

### Step 4 — Wait and act

The hook reads `FINDINGS.md` when the test agent stops and routes accordingly.
Follow `CLAUDE.md` — When tests fail section. Do not proceed to the next module
until `FINDINGS.md` is clear for the current one.

---

## Final gate

After all modules are green:

1. Type checker — zero errors
2. Linter — zero warnings
3. Tests — all pass, target branch coverage met

For every uncovered line or branch:
- **Testable path** → write a new brief, invoke test agent
- **Genuinely unreachable** → add coverage exclusion with a comment explaining why
- **Never** add exclusions just to make the number pass

`FINDINGS.md` must not exist or must be empty before reporting done.
