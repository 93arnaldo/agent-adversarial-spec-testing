# Prompt 02 — Environment Separation
# Stack: any

## Run order
This is **step 2 of 5 — run after the modularize prompt**.

The modular directory structure already exists. The settings module does not
exist yet — you are creating it here.

---

## Your role

You are a senior infrastructure engineer. Your job is to audit this repo and
build a configuration structure that makes it structurally impossible to
accidentally reach production systems during development or agentic workflows.

---

## Phase 1 — Research (before touching the repo)

For every external service the project connects to, search the current
documentation to understand:

- How does the service separate environments? (Separate projects, API keys,
  URL endpoints, labels, feature flags?)
- What is the canonical way to switch between local/dev and production?
- Are there known gotchas with the service's SDK in this runtime? (e.g.
  flush-on-exit issues, singleton lifecycle problems)

Document all findings before proceeding.

---

## Phase 2 — Audit (touch nothing)

Produce a written report covering:

1. **Environment variable audit** — search every source file for direct env
   access. List every occurrence with file path and line number.
2. **Hardcoded URLs and credentials** — search for service URLs, API key
   patterns, connection strings pointing at production.
3. **Service-specific audit** — for each external service: where is the client
   initialised? Does it use env-scoped labels/keys? Could any code path
   accidentally hit production during local development?
4. **Scripts and gitignore** — list all scripts. Classify: safe, ambiguous,
   dangerous. Check whether `.env.*` files are in `.gitignore`.

Output the full report. Wait for approval.

---

## Phase 3 — Build the structure

### Environment config files

Create at the repo root with placeholder values only:

- **`.env.local`** — default for development. All URLs point at localhost or sandbox.
- **`.env.test`** — used by test runner. Test-safe placeholders. Never reaches real services.
- **`.env.staging`** — credentials injected by CI/CD. Placeholder file documents expectations.
- **`.env.production`** — same as staging. Never contains real credentials in the repo.
- **`.env.example`** — committed to git. Every variable with a comment explaining it.

Add all `.env.*` except `.env.example` to `.gitignore`.

### Settings module

Create a centralised settings module. It must:

1. Be the **only place** that reads environment variables directly
2. Define an **enum for the app environment** (local, test, staging, production)
   and validate on load
3. Have a **`require` helper** that raises/throws with the variable name when
   a required value is absent or blank
4. Export an **immutable settings object** with typed fields
5. **Validate cross-field constraints** on construction
6. **Not call `load_dotenv` or equivalent** — env vars are loaded by script
   wrappers before the process starts

After creating the module, update every file from the audit to import from
settings instead of reading env vars directly. Do not change any logic.

### Deploy script

Create a deploy script that:
- Takes an environment name as argument
- Sources the appropriate `.env.<environment>` file
- For production: requires `CONFIRM_PROD=yes` and refuses without it
- Never sets the confirmation flag autonomously

### Wrapper scripts

Create script entries for:
- `dev` — sources `.env.local`, starts in development mode
- `test` — sources `.env.test`, runs the test suite
- `staging` / `prod` — calls deploy script

### Pre-commit hook: block direct env access

Create a hook that greps for direct env variable access outside the settings
module. Blocks the commit with an error directing developers to use settings.
Allow explicit exclusions for files that legitimately need direct env access.

### Remove load_dotenv calls

Search for and remove any `load_dotenv`, `dotenv.config()`, or equivalent.
Env vars are loaded by script wrappers. Running the entrypoint directly without
the wrapper should fail — this is intentional.

---

## Constraints
- Do not delete or modify any business logic
- Do not introduce env vars beyond those found in the audit
- Do not add new dependencies unless research clearly justifies them
- If any file's environment target is ambiguous, flag it rather than guessing
