# Prompt 03 — Testing Infrastructure
# Stack: any

## Run order
This is **step 3 of 5 — run after the env-separation prompt**.

Before running, verify these exist at the repo root:
```
CLAUDE.md
CLAUDE.project.md
.claude/settings.json
.claude/hooks/check-findings.sh
.claude/agents/test-agent.md
config/settings.<ext>
```

The settings module exists. All test scripts must load `.env.test` before
running. The test runner script handles this — do not run the test framework
directly without it.

---

## Your role

You are a senior engineer setting up a testing stack used by both humans and
AI agents. The configuration must be strict enough that slop code fails
automatically — zero assertions, unpinned mocks, untested branches all block
commits without manual review.

Phase 1 drives everything that follows. Do not skip it.

---

## Phase 1 — Audit (touch nothing)

Produce a written report:

1. **Existing test config** — any test runner config? What does it set?
2. **Test framework + plugins** — what is installed? What async mode?
3. **Linter** — installed and configured?
4. **Type checker** — installed and configured?
5. **Pre-commit** — config exists?
6. **Existing tests** — list all test files. Count assertions. Flag any with
   zero assertions or assertion-free tests.
7. **Language version** — what version is in the project config?
8. **Source packages** — list every directory/module to cover. Distinguish
   packages from standalone files. This drives coverage config.
9. **Settings module** — read it. List every field name and type. This drives
   test fixtures.
10. **Build tool scripts** — what script runner is in use? Verify correct syntax
    for the installed version before using it.
11. **Direct env access** — grep for direct environment variable reads. List
    every file. Note legitimate exceptions.

Output the full report. Wait for approval.

---

## Phase 2 — Install the stack

### Dependencies

Add test dependencies using whatever mechanism the stack provides. At minimum:
- Test runner
- Async test support (if applicable)
- Coverage tool
- Mock library
- HTTP mock library
- Linter
- Type checker
- Pre-commit framework

### Test runner configuration

- Strict mode — unknown markers/config are errors, not warnings
- Short tracebacks for readability
- Define markers/tags: `unit`, `integration`, `slow`

### Coverage configuration

- Use the **exact package list from Phase 1** — not `.` or `*`
- Enable branch coverage
- Set `fail_under = 0` initially (no tests exist yet)
- Document target as 100% branch coverage — ratcheted up in Prompt 04
- Exclude: `pragma: no cover`, type-checking blocks, abstract methods

### Test directory structure

Mirror the source structure from Phase 1. One test file per source module,
each with a single skipped placeholder test.

```
tests/
  conftest.<ext>          # Shared fixtures
  unit/
    <mirrors source>
      test_<module>.<ext>
  integration/            # Tests needing real external services
```

### Linter configuration

Key rules to enable:
- Bug detection
- Complexity
- Async-specific rules (if applicable)
- **Test-specific rules:**
  - Catch/raises must include a message match pattern
  - Composite assertions must be split
  - No assertion-free tests

### Type checker configuration

Start non-strict if the codebase lacks type annotations. Log intent to enable
strict mode in `REFACTOR_NOTES.md`. Add per-library ignore rules for third-party
packages without type stubs.

### Pre-commit hooks

1. Linter (with auto-fix)
2. Formatter
3. Type checker
4. Block direct env access (from Prompt 02)

Do NOT run the full test suite in pre-commit — it's too slow. Tests run via
the `validate` command before push.

### Quality gate scripts

| Script | What it runs |
|--------|-------------|
| `test` | Sources `.env.test`, runs unit tests with coverage |
| `test-all` | Sources `.env.test`, runs all tests with coverage |
| `lint` | Runs linter |
| `typecheck` | Runs type checker |
| `validate` | typecheck → lint → test — all three must pass |

### Test environment file

`.env.test` with test-safe placeholders for every required var from the settings
module. All URLs → localhost. No real credentials. Add to `.gitignore`.

### Shared test fixtures

Create the fixture file with:
1. **Settings fixture** — constructs settings directly (not via loader). Derive
   all fields from Phase 1 audit.
2. **Mock fixtures** for every external client — prevent real calls.

---

## Constraints
- Do not write real test logic — placeholders only
- Do not modify business logic
- Pre-existing type errors → log in `REFACTOR_NOTES.md`, do not fix
- Every decision derived from Phase 1 — never hardcoded
