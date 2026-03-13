# CLAUDE.project.md — [Project Name]

Project-specific rules. Read alongside `CLAUDE.md`.

---

## Stack

<!-- REQUIRED: List your runtime, package manager, frameworks, external services, hosting -->
<!-- Example: Python · uv · FastAPI · PostgreSQL · Stripe · Render (Frankfurt) -->
<!-- Example: TypeScript · pnpm · Next.js · Prisma · Vercel -->

---

## Quality gates

<!-- REQUIRED: List the exact commands for your stack -->

```
<runner> test        # tests only
<runner> lint        # linter
<runner> typecheck   # type checker
<runner> validate    # typecheck + lint + test — run before pushing
```

<!-- OPTIONAL: List any linter rules that are particularly important -->
<!-- Example for Python/ruff:
**Python/ruff PT rules block:** `pytest.raises()` without `match=` · `assert a and b`
· `assert x is not None` as sole assertion.
-->

Coverage target: 100% branch. `fail_under` is ratcheted up as tests land — check
your project config for the current threshold. Untested code does not ship.

---

## Environment safety

- **Default is LOCAL.** Never assume staging or production unless explicitly instructed.
- **All env access via `config/settings.<ext>`.** Never read environment variables directly. Pre-commit hook enforces this.

<!-- REQUIRED: Add one section per external service with specific isolation rules -->
<!-- Template for each service:

### [Service Name]
- **Environment scoping:** [how environments are separated — labels, projects, URLs]
- **Local development:** [what the local setup looks like]
- **What must never happen:** [the specific dangerous action to prevent]
- **Key rule:** [the one-line constraint agents must follow]

-->

<!-- Example sections:

### Observability (Langfuse / Datadog / etc.)
- All traces/prompts use env-scoped labels from settings
- Local runs never flush to the production project
- Never hardcode prompt labels or versions

### Database
- Separate dev/staging/prod instances
- Connection URLs come from settings only
- Tests use localhost or in-memory — never real databases

### Third-party APIs
- Separate API keys per environment
- Test environment uses sandbox/test keys
- Never run analytics against real user data in tests

### Production deploys
- `scripts/deploy.sh production` requires `CONFIRM_PROD=yes`
- Never set `CONFIRM_PROD=yes` autonomously

-->
