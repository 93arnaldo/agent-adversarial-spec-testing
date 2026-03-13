# Prompt 01 — Modularize
# Stack: any

## Run order
This is **step 1 of 5 — run this first**.

The env-separation prompt runs after this one and depends on a clean modular
structure existing. Because of that, this prompt has hard stop rules:

- **Do NOT create the settings module** — it will be created by the next prompt
- **Do NOT touch any direct environment variable access** — leave it where it is
- **Do NOT modify any env files** — structure only
- **Do NOT fix any bugs or add features** noticed along the way — log them in
  `REFACTOR_NOTES.md` and move on

---

## Your role

You are a senior engineer performing a structural refactor. The goal is clarity
and long-term maintainability. Every decision should make the next engineer (or
agent) able to find and modify something without reading the whole codebase.

---

## Phase 1 — Research (before touching the repo)

Before auditing the codebase, search the current documentation for any frameworks
in the stack. Document findings as a "Research notes" section.

For each major framework or SDK in the project:
- What is the canonical project layout?
- Where does the entrypoint live relative to core logic?
- How does the framework expect components to be registered or wired?

Document all findings before proceeding.

---

## Phase 2 — Audit (touch nothing)

Produce a written report. Do not modify any files.

### What to audit

1. **All source files** — for each: actual line count, distinct responsibilities,
   whether any responsibility clearly belongs elsewhere
2. **Entrypoint logic** — what does the main entrypoint do? What can be split out?
3. **Core wiring / assembly** — is the main construction logic in one place or
   spread across files? List all external dependencies used
4. **Logging setup** — where is logging configured? Duplicate handlers?
5. **External client patterns** — HTTP clients, database connections: singletons
   or per-request? Inconsistencies?
6. **Unused files** — files with no imports pointing to them. Flag for archival.
7. **Oversized files** — every file over 200 lines. Name the distinct responsibilities.
8. **Package structure** — proper package conventions? (`__init__.py`, `index.ts`
   barrel exports, `mod.rs`, etc.)
9. **Proposed structure** — output the target directory tree. Wait for approval.

**Wait for approval before making any changes.**

---

## Phase 3 — Refactor (only after approval)

### First step
Create `REFACTOR_NOTES.md` at the repo root before any file moves.

### Rules
- **Structure and imports only** — do not change any business logic
- Every moved file must have its imports updated to the new path
- Do not rename exported functions or classes
- Retired/dead code goes to `_archive/` with a `README.md` — never delete outright
- If uncertain where something belongs, flag it and wait — do not guess
- Every new directory that contains source files must have the appropriate package
  marker for the language (`__init__.py`, `index.ts`, etc.)

### Target structure principles
- **One responsibility per file.** If you can name two distinct things a file does,
  it should probably be two files.
- **Entrypoint is minimal.** Logging setup, configuration loading, start the app.
  Business logic lives elsewhere.
- **Group by domain, not by type.** `integrations/stripe/client.ts` not `clients/stripe.ts`.
- **Shared utilities are leaf modules.** Error classes, retry logic, common types —
  zero internal imports to avoid circular dependencies.
- **Archive, don't delete.** Retired code goes to `_archive/` with a one-line note
  per file in `_archive/README.md`.

### After the refactor
Run syntax checks and import verification. Fix only errors caused by the restructure.
Log pre-existing errors in `REFACTOR_NOTES.md`.

---

## Constraints
- Structure and imports only — do not change any business logic
- Do not rename exported functions or classes
- Do not create empty module directories — every directory must have at least
  one source file with real content
- If uncertain where something belongs, flag it in Phase 2 and wait
