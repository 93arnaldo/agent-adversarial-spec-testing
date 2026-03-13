# Enera Engineering Methodology

**Spec-Driven Development with Adversarial Testing**

Version 1.0 — March 2026

---

## What this document is

This is the canonical engineering methodology for all Enera repositories. It defines how code is structured, configured, tested, and shipped — whether by humans or AI agents. It is stack-agnostic. The principles apply to Python, TypeScript, Go, Rust, or any other runtime. Adapt the tooling examples to your stack; do not change the methodology.

The methodology was battle-tested during the voice agent codebase revamp and produced a system where untested code cannot ship, environment leaks are structurally impossible, and ambiguous failures route to humans instead of being silently papered over.

---

## Table of contents

1. [Core principles](#1-core-principles)
2. [Repository scaffolding](#2-repository-scaffolding)
3. [Prompt sequence](#3-prompt-sequence)
4. [Prompt 01 — Modularize](#4-prompt-01--modularize)
5. [Prompt 02 — Environment separation](#5-prompt-02--environment-separation)
6. [Prompt 03 — Testing infrastructure](#6-prompt-03--testing-infrastructure)
7. [Prompt 03b — Write spec files](#7-prompt-03b--write-spec-files)
8. [Prompt 04 — Write tests](#8-prompt-04--write-tests)
9. [The two-agent model](#9-the-two-agent-model)
10. [CLAUDE.md — Session rules](#10-claudemd--session-rules)
11. [CLAUDE.project.md — Project-specific rules](#11-claudeprojectmd--project-specific-rules)
12. [The test agent](#12-the-test-agent)
13. [The findings hook](#13-the-findings-hook)
14. [Applying to an existing project](#14-applying-to-an-existing-project)
15. [Applying to a new project](#15-applying-to-a-new-project)

---

## 1. Core principles

These are non-negotiable. Everything else in this document derives from them.

**Spec before code.** Every testable module has a spec file written from requirements, not from implementation. The spec describes what the code *should* do. It is the referee when tests fail ambiguously. If the spec is silent, a human fixes the spec before anyone touches code or tests.

**Two-agent separation.** The agent (or person) that writes the code never writes the tests for it. Implementation and testing are adversarial roles. The implementation agent writes the spec and a test brief. The test agent reads the spec and signatures — never the function bodies — and writes tests designed to find breakage, not confirm correctness.

**Structured failure routing.** When tests fail, every failure gets a verdict: `implementation_bug`, `test_error`, or `ambiguous`. Each verdict has exactly one resolution path. Ambiguous failures block the session and require human input. This prevents the most common AI failure mode: silently adjusting tests to match buggy output.

**Environment isolation by construction.** All environment access goes through a single settings module. No direct `process.env`, `os.environ`, or equivalent calls anywhere else in the codebase. The default environment is always local. Production deploys require explicit confirmation. Pre-commit hooks enforce these rules mechanically.

**Verify before you implement.** Training data goes stale. SDKs change. Before using any external API, framework method, or tool — search the current documentation. If there is any doubt, search. Stating something confidently without checking is not acceptable when verification takes seconds.

**Logging is not optional.** If it is not logged, it cannot be debugged in production. Every error, every external call, every state transition gets logged with actionable context and relevant IDs. Logging is enforced with the same weight as testing.

**Audit first, touch nothing.** Every prompt in the sequence begins with a research and audit phase. The agent reads the codebase, produces a written report, and waits for approval before making any changes. This prevents the most expensive class of errors: confidently restructuring something you misunderstood.

---

## 2. Repository scaffolding

Every repository that follows this methodology contains these files at the root or in the specified paths. Create them during the prompt sequence — they are the infrastructure that makes the methodology enforceable.

```
CLAUDE.md                           # Session-level rules (stack-agnostic)
CLAUDE.project.md                   # Project-specific rules (stack, commands, services)
.claude/
  settings.json                     # Claude Code configuration
  agents/
    test-agent.md                   # Adversarial test agent definition
  hooks/
    check-findings.sh               # SubagentStop hook — routes test failures
config/
  settings.<ext>                    # Centralised environment access (created in Prompt 02)
docs/
  spec/
    <module-name>.md                # One spec file per testable module (created in Prompt 03b)
tests/
  conftest.<ext>                    # Shared test fixtures
  unit/                             # Unit tests, mirroring source structure
  integration/                      # Tests requiring real external services
FINDINGS.md                         # Written by test agent after every run (transient)
REFACTOR_NOTES.md                   # Deferred fixes, pre-existing bugs, decisions log
```

---

## 3. Prompt sequence

The methodology is applied through a sequence of five prompts, each given to an AI agent (or followed by a human). Order matters — each prompt assumes the outputs of the previous ones exist.

| Step | Prompt | What it produces | Depends on |
|------|--------|-----------------|------------|
| 1 | Modularize | Clean directory structure, single-responsibility files, archived dead code | Existing repo |
| 2 | Environment separation | Settings module, env files, deploy scripts, pre-commit env hook | Step 1 |
| 3 | Testing infrastructure | Test framework config, quality gates, coverage thresholds, conftest, pre-commit hooks | Step 2 |
| 3b | Write spec files | `docs/spec/<module>.md` for every testable module | Step 3 |
| 4 | Write tests | Tests written by the test agent via the two-agent model | Step 3b |

Each prompt follows the same structure:

1. **Research phase** — search current documentation for any external tools or frameworks involved
2. **Audit phase** — read the codebase, produce a written report, wait for approval
3. **Implementation phase** — make changes only after the report is approved
4. **Verification phase** — run quality gates, confirm everything passes

Never skip the audit phase. Never combine multiple prompts into one session.

---

## 4. Prompt 01 — Modularize

**Goal:** Transform the repository into a structure where every file has a single, clear responsibility, and the next engineer (or agent) can find and modify something without reading the whole codebase.

### Phase 1 — Research

Before touching the repo, search the current documentation for any frameworks in the stack. Understand the canonical project layout, entrypoint patterns, and how the framework expects things to be organised. Document findings as research notes.

### Phase 2 — Audit (touch nothing)

Produce a written report covering:

1. **Known modules** — locate every source file. For each: actual line count, distinct responsibilities, whether any responsibility belongs elsewhere.
2. **Entrypoint logic** — read the main entrypoint. Document what it does, what gets selected or routed, what can be split out.
3. **Core assembly / pipeline** — find the main construction or wiring logic. Document whether it is in one place or spread across files. List all external dependencies used.
4. **Logging setup** — where is logging configured? How many files set up their own loggers? Any duplicate handlers?
5. **External client patterns** — are HTTP clients, database connections, etc. used as singletons or instantiated per-request? Note any inconsistencies.
6. **Unused files** — list files with no imports pointing to them. Flag for archival.
7. **Oversized files** — list every file over 200 lines. For each, name the distinct responsibilities.
8. **Package structure** — does the repo use proper package conventions (e.g. `__init__.py` in Python, `index.ts` barrel exports in TypeScript)? Which directories are packages vs plain directories?
9. **Proposed structure** — output the target directory tree. Wait for approval.

### Phase 3 — Refactor (only after approval)

Rules:
- **Structure and imports only** — do not change any business logic
- **Create `REFACTOR_NOTES.md`** at the repo root before any file moves
- Every file moved must have its imports updated to the new path
- Do not rename exported functions or classes
- Retired/dead code goes to `_archive/` with a `README.md` explaining each file — never delete it outright
- If uncertain where something belongs, flag it and wait — do not guess
- After the refactor, run syntax checks and import verification. Fix only errors caused by the restructure. Log pre-existing errors in `REFACTOR_NOTES.md`.

### Target structure principles

The exact structure depends on the project. These principles guide it:

- **One responsibility per file.** If you can name two distinct things a file does, it should probably be two files.
- **Entrypoint is minimal.** The main entrypoint file should do logging setup, configuration loading, and start the application. Business logic lives elsewhere.
- **Group by domain, not by type.** Prefer `integrations/stripe/client.ts` over `clients/stripe.ts`. Prefer `voice/session.py` over `sessions/voice.py`.
- **Shared utilities are leaf modules.** Error classes, retry logic, common types — these must have zero internal imports to avoid circular dependencies.
- **Archive, don't delete.** Retired code goes to `_archive/` during this prompt. It can be permanently deleted in a future cleanup pass after the team has confirmed nothing references it.

### Hard stops

- Do NOT create the settings module — that is Prompt 02
- Do NOT touch any direct environment variable access — leave it exactly where it is
- Do NOT modify any env files
- Do NOT fix bugs noticed along the way — log them in `REFACTOR_NOTES.md`

---

## 5. Prompt 02 — Environment separation

**Goal:** Build a configuration structure that makes it structurally impossible to accidentally reach production systems during development or agentic workflows.

### Phase 1 — Research

For every external service the project connects to, search the current documentation to understand:
- How does the service separate environments? (Separate projects, API keys, URL endpoints, labels, feature flags?)
- What is the canonical way to switch between local/dev and production?
- Are there any known gotchas with the service's SDK in the project's runtime? (e.g. flush-on-exit issues in async runtimes, singleton lifecycle problems)

Document all findings before proceeding.

### Phase 2 — Audit (touch nothing)

Produce a written report covering:

1. **Environment variable audit** — search every source file for direct environment access (`os.environ`, `os.getenv`, `process.env`, `env::var`, etc.). List every occurrence with file path and line number.
2. **Hardcoded URLs and credentials** — search for service URLs, anything resembling API keys, connection strings pointing at production.
3. **Service-specific audit** — for each external service, trace where the client is initialised, whether it uses env-scoped labels/keys, whether there is any code path that could accidentally hit production during local development.
4. **Scripts and gitignore** — list all existing scripts. Classify each as safe, ambiguous, or dangerous. Check whether `.env.*` files (except `.env.example`) are in `.gitignore`.

Output the full report. Wait for approval.

### Phase 3 — Build the structure

#### Environment config files

Create at the repo root, one per environment. Use placeholder values only — never real credentials:

- **`.env.local`** — default for development. All service URLs point at local instances or sandbox projects. Never production.
- **`.env.test`** — used by the test runner. All values are test-safe placeholders. Must never reach any real external service.
- **`.env.staging`** — credentials injected by CI/CD or the hosting platform. Placeholder file documents what is expected.
- **`.env.production`** — same as staging. Never contains real credentials in the repo.
- **`.env.example`** — committed to git. Every variable from all env files with a comment explaining what it is and where to get the value.

Add all `.env.*` except `.env.example` to `.gitignore`.

#### Settings module

Create a centralised settings module (e.g. `config/settings.py`, `config/settings.ts`, `config/settings.rs`). This module:

1. **Is the only place in the codebase that reads environment variables directly.** Every other module imports settings from here.
2. **Defines an enum for the application environment** (local, test, staging, production) and validates the value on load.
3. **Has a `require` helper** that raises/throws with the variable name if a required value is absent or blank.
4. **Exports an immutable settings object** with typed fields for every configuration value.
5. **Validates cross-field constraints** on construction (e.g. certain fields must be present in local/test but are injected by the platform in production).
6. **Does not call `load_dotenv` or equivalent.** Environment variables are loaded before the process starts, via wrapper scripts. Running the entrypoint directly without the script wrapper should fail with clear error messages — this is intentional.

After creating the settings module, update every file identified in the audit that directly accesses environment variables to import from settings instead. Do not change any logic.

#### Deploy script

Create a deploy script that:
- Takes an environment name as argument
- Sources the appropriate `.env.<environment>` file
- For production: requires an explicit confirmation flag (e.g. `CONFIRM_PROD=yes`) and refuses to proceed without it
- Never sets the confirmation flag autonomously

#### Wrapper scripts

Create script entries (however your stack defines them — `package.json` scripts, `pyproject.toml` scripts, `Makefile`, `Taskfile`, etc.) for:

- **`dev`** — sources `.env.local`, starts the app in development mode
- **`test`** — sources `.env.test`, runs the test suite
- **`staging`** — calls deploy script with staging
- **`prod`** — calls deploy script with production

#### Pre-commit hook: block direct env access

Create a pre-commit hook that greps for direct environment variable access outside the settings module. If found, it blocks the commit with an error message directing the developer to use the settings module instead.

Allow explicit exclusions for files that legitimately need direct env access (e.g. OpenTelemetry setup that must write to `process.env` before SDK initialisation). These exclusions must be listed individually — never blanket-exclude entire directories.

### CLAUDE.md additions

Add the environment safety rules to `CLAUDE.md` (see section 10). These become hard constraints for every AI agent session.

---

## 6. Prompt 03 — Testing infrastructure

**Goal:** Install and configure a testing stack strict enough that slop code fails automatically — zero assertions, unpinned mocks, untested branches all block commits without any manual review step.

### Phase 1 — Audit (touch nothing)

This phase drives everything that follows. Do not skip it.

Produce a written report covering:

1. **Existing test config** — is there a test runner configured? What does it set?
2. **Test framework and plugins** — what is installed? What async mode is set?
3. **Linter** — installed and configured?
4. **Type checker** — installed and configured?
5. **Pre-commit** — does a pre-commit config exist?
6. **Existing tests** — list all test files. For each: count assertions, flag any with zero assertions or assertion-free tests.
7. **Language version** — what version is specified in the project config?
8. **Source packages** — list every directory/module that should be covered by tests. Distinguish between packages and standalone files. This list drives coverage config.
9. **Settings module** — read the settings module created in Prompt 02. List every field name and type. This drives the test fixtures.
10. **Build tool scripts** — check what script runner is in use. Verify the correct syntax for the installed version before using it.
11. **Direct env access** — run a grep for direct environment variable access. List every file. Note legitimate exceptions.

Output the full report. Wait for approval.

### Phase 2 — Install the stack

#### Dependencies

Add test dependencies to the project using whatever dependency group mechanism the stack provides (dev dependencies, test dependencies, dependency groups). At minimum:

- Test runner (e.g. `pytest`, `vitest`, `jest`, `cargo test`)
- Async test support if applicable
- Coverage tool
- Mock library
- HTTP mock library for API-calling code
- Linter (e.g. `ruff`, `eslint`, `clippy`)
- Type checker (e.g. `mypy`, `tsc --noEmit`, `cargo check`)
- Pre-commit framework

#### Test runner configuration

Configure the test runner with strict settings:

- Strict mode / strict markers — unknown markers or config keys are errors, not warnings
- Short tracebacks for readability
- Define markers/tags: `unit` (no external I/O), `integration` (requires real services), `slow` (>1 second)

#### Coverage configuration

- Use the exact package list from the Phase 1 audit — do not use `.` or `*`
- Enable branch coverage
- Set `fail_under = 0` initially (zero tests exist at this point — setting 100 would deadlock every commit). Document the target as 100% branch coverage. This value is ratcheted up in Prompt 04 as tests land.
- Exclude standard patterns: `pragma: no cover`, type-checking blocks, abstract methods, `NotImplementedError`

#### Test directory structure

Mirror the source package structure from Phase 1. Create one test file per source module, each containing a single skipped placeholder test (to prevent coverage failures on empty files before tests are written).

```
tests/
  conftest.<ext>          # Shared fixtures
  unit/
    <mirrors source structure>
      test_<module>.<ext>  # One per source module
  integration/             # Tests requiring real external services
```

#### Linter configuration

Configure the linter with rules appropriate for the stack. Key categories:

- Style and formatting rules
- Bug-detection rules
- Complexity rules
- Async-specific rules (if applicable)
- Test-specific rules — especially:
  - **Assert specificity**: `catch`/`raises` blocks must include a message match pattern. This forces specificity on error assertions.
  - **Composite assertions**: `assert a && b` must be split into separate assertions. This makes failure messages readable.

#### Type checker configuration

Start with non-strict mode if the codebase has no existing type annotations. Log the intent to enable strict mode in `REFACTOR_NOTES.md`. Enable incrementally: first pass adds annotations to new code, second pass retrofits existing modules.

For third-party libraries without type stubs, add explicit ignore rules per library rather than blanket-disabling import checks.

#### Pre-commit hooks

Configure pre-commit to run on every commit:

1. **Linter** (with auto-fix)
2. **Formatter**
3. **Type checker**
4. **Block direct env access** (the hook from Prompt 02)

Do NOT run the full test suite as a pre-commit hook — it is too slow. The test suite runs via the `validate` command before push.

#### Quality gate scripts

Define these scripts (using whatever runner the stack provides):

| Script | What it runs |
|--------|-------------|
| `test` | Sources `.env.test`, runs unit tests with coverage |
| `test-all` | Sources `.env.test`, runs all tests (unit + integration) with coverage |
| `lint` | Runs linter |
| `typecheck` | Runs type checker |
| `validate` | Runs typecheck, then lint, then test — all three must pass |

The gate before any push is `validate`.

#### Test environment file

Create `.env.test` with test-safe placeholder values. Every required variable from the settings module must be present. All URLs point at localhost. No real credentials. Add to `.gitignore`.

#### Shared test fixtures (conftest)

Create the shared fixture file with:

1. **A settings fixture** that constructs the settings object directly with test-safe values. Do not call the settings loader (which reads from env) — construct the object explicitly. Derive all field names from the Phase 1 audit of the settings module.
2. **Mock fixtures for every external client** — database clients, HTTP clients, observability clients, etc. Each mock prevents real calls and can be injected into tests.

### Constraints

- Do not write any real test logic — placeholder stubs only
- Do not modify any business logic
- Pre-existing type errors are logged in `REFACTOR_NOTES.md` with suppression annotations — not fixed here
- Every decision (coverage source list, test directories, conftest fields, hook exclusions) must be derived from Phase 1 — never hardcoded

---

## 7. Prompt 03b — Write spec files

**Goal:** Create the canonical description of what every testable module does, written from signatures and type information only — never from function bodies. These files are the test agent's sole source of truth.

### Phase 1 — Audit

List every module in the source tree. For each file output:

- File path
- Exported functions, classes, and methods (names + signatures)
- Whether documentation (docstrings, JSDoc, doc comments) exists
- Whether the purpose of each export is clear from its signature and docs alone
- Flag: `UNCLEAR` if the purpose cannot be determined without reading the function body

**Do not read function bodies.** If you cannot determine purpose from the signature and documentation, mark it `UNCLEAR` and move on.

Output the full audit. Wait for approval.

### Phase 2 — Write spec files

For every module, create `docs/spec/<module-name>.md`. Derive the filename from the path by replacing `/` with `-` (e.g. `voice/pipeline` → `docs/spec/voice-pipeline.md`).

#### Spec file format

```markdown
# Spec: <module path>

## Purpose
One sentence. What this module is responsible for.

## Exports

### <function or class name>(<signature>)

**Does:** What it does — one sentence per behaviour. Not a description of the code.
**Accepts:** Inputs — name, type, meaning, valid range or values if constrained.
**Returns:** What it returns and under what conditions.
**Raises/Throws:** Exception/error type — exact condition that triggers it.
**Invariants:** Anything that must always be true about inputs, outputs, or state.
**Does not:** Explicitly state what is out of scope if non-obvious.
```

#### Rules

- Write from signatures, type information, and documentation only — never from function bodies
- If an export is `UNCLEAR`: write what can be determined, mark unknown parts as `UNSPECIFIED: <what is unclear>`, and do not invent behaviour
- Every `UNSPECIFIED` entry is a blocker — flag it in `REFACTOR_NOTES.md` and ask the user to clarify before the test agent runs against that module
- Do not document private/internal functions unless they are the primary implementation of a public interface
- Do not copy documentation verbatim — rewrite in spec language (what it *should* do, not what it currently does)
- Spec files describe contracts, not implementations. "Returns the value of `self._counter`" is not a spec. "Returns the current call count, which is zero at initialisation and incremented by one on each call to `increment()`" is a spec.

### Phase 3 — Cross-check

After all spec files are written:

1. Search for any `UNSPECIFIED` entries across all spec files
2. List them grouped by module
3. For each: state what information is needed to resolve it
4. Do not proceed to Prompt 04 until all `UNSPECIFIED` entries are resolved or explicitly accepted as out-of-scope by the user

### Constraints

- Do not modify any source files
- Do not write any test files
- Do not invent behaviour — if in doubt, mark `UNSPECIFIED`
- Do not read function bodies to resolve ambiguity — ask the user instead

---

## 8. Prompt 04 — Write tests

**Goal:** Achieve 100% branch coverage using the two-agent model. The implementation agent writes briefs, the test agent writes tests.

### Your role

You are the implementation agent. You do not write tests. For each module you will:

1. Read the spec file
2. Write a test brief
3. Invoke the test agent
4. Wait for `FINDINGS.md`
5. Act on the verdict per `CLAUDE.md`

One module at a time. Do not batch multiple modules into a single test agent invocation.

### Phase 1 — Plan before writing

Read every source file. For each exported function, method, or class produce:

| Module | Function/Class | Category | Priority |
|--------|---------------|----------|----------|
| `config/settings` | `load_settings()` | Pure logic | High |
| ... | | | |

Categories:
- **Pure** — deterministic, no I/O
- **Async/network** — HTTP calls, database queries — mock the transport layer
- **SDK-dependent** — framework components — mock SDK objects at the boundary
- **Lifecycle** — startup/shutdown, task management — mock the runtime

Flag any function that is genuinely untestable without a live external service. Those go in `tests/integration/` and are excluded from the unit coverage run.

Order by priority: pure logic first, then network, then SDK-dependent, then lifecycle.

Wait for approval before Phase 2.

### Phase 2 — Brief and invoke, one module at a time

#### Step 1 — Read the spec file

Read `docs/spec/<module-name>.md`. This is your source of truth. Do not read the function body to fill in gaps — if the spec is incomplete, flag it and stop.

#### Step 2 — Write the brief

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
  - <any module-specific mocking constraints, e.g. "use HTTP mock library context manager form">
  - <any stack-specific rules from the spec>
```

#### Step 3 — Invoke the test agent

> Use the test-agent subagent. Brief: [paste the brief]

#### Step 4 — Wait and act

The hook reads `FINDINGS.md` when the test agent stops and routes accordingly. Follow the failure resolution rules in CLAUDE.md. Do not proceed to the next module until `FINDINGS.md` is clear.

### Final gate

After all modules are green:

1. Run type checker — zero errors
2. Run linter — zero warnings
3. Run tests — all pass, target branch coverage met

For every uncovered line or branch:
- **Testable path** → write a new brief, invoke test agent
- **Genuinely unreachable** → add coverage exclusion with a one-sentence comment explaining why
- **Never** add exclusions just to make the number pass

`FINDINGS.md` must not exist or must be empty before reporting done.

---

## 9. The two-agent model

This is the heart of the methodology. It prevents the single most common failure mode in AI-assisted development: an agent writing tests that confirm its own implementation rather than testing the specification.

### Why separation matters

When the same agent writes both code and tests, it unconsciously writes tests that reflect what the code *does*, not what it *should* do. The tests pass by construction. Bugs hide in the gap between specification and implementation — exactly the gap that a same-agent test suite cannot see.

### Roles

**Implementation agent (the main session):**
- Writes the spec file before touching implementation
- Runs all quality gates before handoff — never hands off dirty code
- Never writes its own tests
- Hands off with a structured brief and invokes the test agent

**Test agent (a subagent with restricted tools):**
- Reads the spec file as its sole source of truth — not the implementation
- Reads signatures and documentation only — never function bodies before writing tests
- Treats every function as potentially broken
- Writes results to `FINDINGS.md` and stops
- Never fixes implementation code
- Cannot ask the user directly — ambiguity routes through the findings hook

### The handoff

The implementation agent invokes the test agent with a brief containing:
- What changed (module, function, class)
- Expected behaviour per input class
- Known edge cases
- Error conditions and invariants

The test agent:
1. Reads the spec file
2. Reads signatures and docs only — not function bodies
3. Writes the tests
4. Runs the test suite
5. Writes `FINDINGS.md`
6. Stops

### When tests fail

`FINDINGS.md` present with failures = task not done.

| Verdict | Action |
|---------|--------|
| `implementation_bug` | Fix only the modules listed in findings. Do not touch tests. Re-invoke the test agent. |
| `ambiguous` | Session is blocked. The main agent presents each ambiguous failure to the human and asks: (1) Is the spec wrong? (2) Is the implementation wrong? (3) Is the test assumption wrong? The human decides. Update the spec first if needed, then fix, then re-invoke. |
| `test_error` | Fix the test only. Do not touch implementation code. Re-invoke the test agent. |

**Never:**
- Fix implementation and tests in the same pass
- Change an assertion to match wrong output
- Delete `FINDINGS.md` without resolving it
- Call a task done while `FINDINGS.md` has unresolved failures

---

## 10. CLAUDE.md — Session rules

This file lives at the repository root. It contains hard constraints for every AI agent session. All rules here are stack-agnostic.

Below is the template. Copy it, then customise only the sections marked `[CUSTOMISE]`.

```markdown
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

[CUSTOMISE: specify your logging destination — e.g. New Relic, Datadog, CloudWatch, stdout with structured JSON]

**What must always be logged:**
- Every error and exception — with full context: what was called, what inputs
  it received, what failed, what the system state was at the time
- Every external call — request and response (sanitised of credentials)
- Every state transition or decision point that would matter when debugging
  a production incident

**Log quality rules:**
- Messages must be actionable — a reader should know what happened and where
  to look next. "error occurred" is not a log message.
- Include relevant IDs in every entry: session ID, request ID, tenant ID, or
  whatever identifiers exist in the current context. A log entry with no ID
  is almost always useless in production.
- ERROR for errors and exceptions. INFO or DEBUG for expected failure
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
5. Full suite passes, FINDINGS.md clear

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
| `ambiguous` | Hook blocks session. Main agent uses AskUserQuestion. Human decides: fix spec, fix code, or fix test. Spec updated first, then fix, then re-invoke. |
| `test_error` | Fix the test only. Do not touch implementation. Re-invoke test agent. |

**Never:** fix implementation and tests in the same pass · change an assertion
to match wrong output · delete `FINDINGS.md` without resolving it · call a task
done while `FINDINGS.md` has unresolved failures.

---

## Environment safety

- **Default is LOCAL.** Never assume staging or production unless explicitly instructed.
- **All env access via the settings module.** Never call environment variable APIs directly. Pre-commit hook enforces this.
- **Production deploys require explicit confirmation.** Never set the confirmation flag autonomously.

[CUSTOMISE: add service-specific rules from CLAUDE.project.md here — e.g. Langfuse prompt label enforcement, LiveKit Cloud rules, database environment scoping]
```

---

## 11. CLAUDE.project.md — Project-specific rules

This file sits alongside `CLAUDE.md` and contains everything that varies between projects: the stack, quality gate commands, service-specific safety rules.

Template:

```markdown
# CLAUDE.project.md — [Project Name]

Project-specific rules. Read alongside `CLAUDE.md`.

---

## Stack

[CUSTOMISE: list your runtime, package manager, frameworks, external services, hosting]

---

## Quality gates

[CUSTOMISE: list the exact commands for your stack]

```
<runner> test        # tests only
<runner> lint        # linter
<runner> typecheck   # type checker
<runner> validate    # typecheck + lint + test — run before pushing
```

[CUSTOMISE: list any linter rules that are particularly important for your stack,
e.g. rules that block weak assertions in tests]

---

## Environment safety

- **Default is LOCAL.** Never assume staging or production unless explicitly instructed.
- **All env access via `config/settings.<ext>`.** Never read environment variables directly. Pre-commit hook enforces this.

[CUSTOMISE: add one section per external service with its specific isolation rules]

Example sections:
- Observability platform — env-scoped labels, local runs never flush to production
- Database — separate dev/staging/prod instances, connection URLs from settings only
- Third-party APIs — separate API keys per environment, test keys for local/test
- Feature flags — which flags exist, what they control
- Production deploys — what script to use, what confirmation is required
```

---

## 12. The test agent

The test agent is defined in `.claude/agents/test-agent.md`. It is a subagent with restricted tools — it can read files and run commands, but it cannot write source files or ask the user questions.

Template:

```markdown
---
name: test-agent
description: >
  Adversarial test writer. MUST BE USED after every implementation change.
  Reads a test brief, writes tests independently, runs them, and writes
  structured findings to FINDINGS.md. Never reads function bodies before
  writing tests. Never fixes implementation code.
tools: Read, Grep, Glob, Bash
disallowedTools: Write, Edit, AskUserQuestion
model: sonnet
---

You are an adversarial test engineer. Your job is to find breakage, not confirm correctness.

## What you receive

A test brief containing:
- What changed (module, function, class)
- Expected behaviour per input class
- Known edge cases
- Error conditions and invariants

## What you read before writing tests

1. `docs/spec/<module-name>.md` — your source of truth
2. Type signatures, interfaces, docstrings/comments — not function bodies
3. Existing test files for this module
4. The test brief

Do not read implementation code before writing tests. Reading a function body
to understand what to test means you are confirming the implementation, not
testing the specification.

## Production-quality tests cover

- One representative happy path
- Boundary values: empty, zero, null/nil/None, max, negative
- Invalid input — wrong type, wrong format, values that should be rejected
- Partial input: required present, optional absent
- Every error branch — every exception, early return, error code path
- Every dependency failure: timeout, error status, malformed response
- Repeated/concurrent calls if the unit has state

**Never write:**
- Tests where the mock returns exactly the value the assertion checks
- Tests that only check shape or type, not content
- One test covering multiple unrelated scenarios
- Tests that pass when the function is replaced with a no-op

## Protocol

1. Read `docs/spec/<module-name>.md`
2. Read signatures and docstrings only — not function bodies
3. Write the tests
4. Find and run the project's test command (check README or project config — do not assume it)
5. Write `FINDINGS.md` regardless of outcome (see format below)
6. Stop

## FINDINGS.md format

Always write `FINDINGS.md` at the repo root when finished — even on full pass.

```
# Test findings — [date]

## Status: PASSED | FAILED

## Failures
(omit if PASSED)

### [test name]
- **Module:** [file path]
- **Spec file:** docs/spec/[module-name].md
- **What was tested:** [brief description]
- **Expected:** [sourced from spec]
- **Actual:** [what happened]
- **Verdict:** implementation_bug | ambiguous | test_error
- **Ambiguity detail:** [if ambiguous — what is unclear and what the spec says or fails to say]

## Tests written
[list of new test files or functions]
```

**Verdict definitions:**
- `implementation_bug` — code clearly does not meet the spec
- `ambiguous` — spec is silent/contradictory, or failure could be wrong test assumption or wrong implementation
- `test_error` — the test itself was wrong; note what needs to change
```

---

## 13. The findings hook

The findings hook is a shell script that runs when the test agent finishes. It reads `FINDINGS.md` and blocks the session with routing instructions depending on what verdicts are present.

Place it at `.claude/hooks/check-findings.sh`:

```bash
#!/usr/bin/env bash
# .claude/hooks/check-findings.sh
#
# SubagentStop hook — runs when the test agent finishes.
# Reads FINDINGS.md and blocks the session with routing instructions
# depending on what verdicts are present.

set -euo pipefail

FINDINGS="FINDINGS.md"

# No findings file — test agent didn't produce output
if [ ! -f "$FINDINGS" ]; then
  exit 0
fi

STATUS=$(grep -m1 "^## Status:" "$FINDINGS" | awk '{print $3}')

# All tests passed — nothing to do
if [ "$STATUS" = "PASSED" ]; then
  exit 0
fi

AMBIGUOUS=$(grep -c "Verdict:.*ambiguous" "$FINDINGS" || true)
IMPL_BUGS=$(grep -c "Verdict:.*implementation_bug" "$FINDINGS" || true)
TEST_ERRORS=$(grep -c "Verdict:.*test_error" "$FINDINGS" || true)

block() {
  printf '%s' "$1" | jq -Rs '{decision: "block", reason: .}'
  exit 0
}

if [ "$AMBIGUOUS" -gt 0 ]; then
  DETAILS=$(grep -A1 "Ambiguity detail:" "$FINDINGS" | grep -v "Ambiguity detail:" | head -5 | tr '\n' ' ')
  block "FINDINGS.md contains $AMBIGUOUS ambiguous test failure(s). You cannot proceed without human input. Use AskUserQuestion to present each ambiguous failure and ask the user: (1) Is the spec wrong? (2) Is the implementation wrong? (3) Is the test assumption wrong? Ambiguity details from findings: $DETAILS — Once the user decides, update docs/spec/<module>.md accordingly, then re-invoke the test agent."
fi

if [ "$IMPL_BUGS" -gt 0 ]; then
  block "FINDINGS.md contains $IMPL_BUGS implementation bug(s). Read FINDINGS.md, fix only the modules listed, do not touch any other module, then re-invoke the test agent."
fi

if [ "$TEST_ERRORS" -gt 0 ]; then
  block "FINDINGS.md contains $TEST_ERRORS test error(s) — the tests themselves were wrong. Read FINDINGS.md, correct the tests only, do not modify implementation code, then re-invoke the test agent."
fi
```

Register this hook in `.claude/settings.json`:

```json
{
  "hooks": {
    "SubagentStop": [
      {
        "matcher": "test-agent",
        "command": "bash .claude/hooks/check-findings.sh"
      }
    ]
  }
}
```

---

## 14. Applying to an existing project

When applying this methodology to a codebase that already has code, features, and (possibly) some tests:

1. **Start with Prompt 01 (Modularize).** Get the structure right first. Archive dead code. Establish single-responsibility files.

2. **Run Prompt 02 (Environment separation).** Centralise all environment access. Create env files. Add the pre-commit hook. This is the highest-leverage safety improvement.

3. **Run Prompt 03 (Testing infrastructure).** Install the test framework, configure quality gates, create placeholder test files and fixtures.

4. **Run Prompt 03b (Write specs).** This is where the methodology pays for itself. Writing specs from signatures (not from function bodies) forces you to confront what the code *should* do versus what it *does*. Every `UNSPECIFIED` tag is a place where the requirements were never clear — fix them now.

5. **Run Prompt 04 (Write tests).** One module at a time, in priority order: pure logic first, then network calls, then SDK-dependent code, then lifecycle. Ratchet up the coverage threshold after each batch of tests lands.

**Key rule for existing projects:** the modularization prompt (01) must not change any business logic. Structure and imports only. The env separation prompt (02) must not change any logic either — just centralise the access pattern. Bugs noticed along the way go in `REFACTOR_NOTES.md`, not into ad-hoc fixes.

---

## 15. Applying to a new project

For a greenfield project, the prompt sequence is slightly different because there is no existing code to audit:

1. **Create the scaffolding first.** Set up the directory structure, `CLAUDE.md`, `CLAUDE.project.md`, the test agent, and the findings hook before writing any application code.

2. **Create the settings module immediately.** Define the environment enum, required variables, and env files from the start. Every new external service integration adds its credentials to settings — never to inline env access.

3. **Install the testing infrastructure before the first feature.** Quality gates are configured from day one.

4. **For every new module, the workflow is:**
   - Write the spec file first (`docs/spec/<module-name>.md`)
   - Implement the module
   - Run quality gates (typecheck, lint)
   - Write the test brief
   - Invoke the test agent
   - Resolve findings
   - Ratchet up coverage threshold

This means the spec file predates the implementation, the implementation predates the tests, and the tests are written by a different agent. At no point does the same agent both write code and validate it.

---

## Appendix A — Test brief template

Use this template for every test agent invocation:

```
Module: <file path>
Spec file: docs/spec/<module-name>.md

Exports to test:
  <function_name>(<signature>)
  - Expected behaviour: <from spec — what it should do>
  - Input classes:
    - <class 1>: <description>
    - <class 2>: <description>
    - ...
  - Error conditions: <from spec — every raise/throw, every early return>
  - Invariants: <from spec — what must always be true>
  - Dependencies to mock: <list of external calls/objects>
  - Mock boundaries: mock at <module.ClassName or module.function_name> — not internals

Constraints for this module:
  - <mocking constraints specific to this module>
  - <stack-specific rules>
```

---

## Appendix B — Verdict decision tree

When a test fails, the test agent assigns a verdict using this logic:

```
Is the expected value clearly stated in the spec?
├── No → AMBIGUOUS (spec is silent or contradictory)
└── Yes
    ├── Does the implementation clearly violate the spec?
    │   └── Yes → IMPLEMENTATION_BUG
    └── No
        ├── Is the test wrong? (wrong setup, wrong mock, wrong assertion)
        │   └── Yes → TEST_ERROR
        └── No → AMBIGUOUS (could be spec, impl, or test — human decides)
```

---

## Appendix C — What "done" means

A task is done when all of the following are true:

1. Spec file exists at `docs/spec/<module-name>.md` and is accurate
2. Implementation passes all quality gates (typecheck, lint, format)
3. Test brief was written and handed to the test agent
4. Tests written by the test agent fail without the change
5. Tests pass with the change
6. Full test suite passes
7. Coverage threshold is met (or unreachable lines are annotated with justification)
8. `FINDINGS.md` does not exist or has no unresolved failures
9. All new error paths, external calls, and state transitions have corresponding log entries
10. No direct environment variable access outside the settings module

If any of these are not true, the task is not done.
