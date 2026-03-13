# Prompt 03b — Write Spec Files
# Stack: any

## Run order
This is **step 3b of 5 — run after the testing-infrastructure prompt, before write-tests**.

The modular structure, settings module, and testing infrastructure exist. Tests
do not exist yet. Spec files are written now so the test agent has a source of
truth that predates both the tests and any test brief.

---

## Your role

You are writing the canonical description of what this codebase does — from
signatures, type hints, and docstrings only, not from function bodies. These
files will be used by the test agent as its sole source of truth. If a spec
file is wrong, every test derived from it will be wrong. Take this seriously.

---

## Phase 1 — Audit

List every module in the source tree. For each file output:
- File path
- Exported functions, classes, and methods (names + signatures)
- Whether documentation (docstrings, JSDoc, doc comments) exists
- Whether the purpose of each export is clear from signature and docs alone
- Flag: `UNCLEAR` if purpose cannot be determined without reading the function body

Do not read function bodies. If you cannot determine purpose from signature and
documentation, mark it `UNCLEAR` and move on.

Output the full audit. Wait for approval.

---

## Phase 2 — Write spec files

For every module, create `docs/spec/<module-name>.md`. Derive the filename from
the path by replacing `/` with `-` (e.g. `voice/pipeline` → `docs/spec/voice-pipeline.md`).

### Spec file format

```markdown
# Spec: <module path>

## Purpose
One sentence. What this module is responsible for.

## Exports

### <function or class name>(<signature>)

**Does:** What it does — one sentence per behaviour.
**Accepts:** Inputs — name, type, meaning, valid range if constrained.
**Returns:** What it returns and under what conditions.
**Raises/Throws:** Exception/error type — exact condition that triggers it.
**Invariants:** Anything that must always be true about inputs, outputs, or state.
**Does not:** Explicitly state what is out of scope if non-obvious.
```

### Rules

- Write from signatures, type info, and docs only — never from function bodies
- If an export is `UNCLEAR`: write what can be determined, mark unknown parts as
  `UNSPECIFIED: <what is unclear>`, do not invent behaviour
- Every `UNSPECIFIED` entry is a blocker — flag in `REFACTOR_NOTES.md` and ask
  the user to clarify before test agent runs against that module
- Do not document private/internal functions unless they are the primary
  implementation of a public interface
- Do not copy docs verbatim — rewrite in spec language (what it *should* do)
- Describe contracts, not implementations

---

## Phase 3 — Cross-check

After all spec files are written:

1. Search for any `UNSPECIFIED` entries
2. List them grouped by module
3. For each: state what information is needed to resolve it
4. Do not proceed to Prompt 04 until all resolved or accepted as out-of-scope

---

## Constraints
- Do not modify any source files
- Do not write any test files
- Do not invent behaviour — if in doubt, mark `UNSPECIFIED`
- Do not read function bodies to resolve ambiguity — ask the user
