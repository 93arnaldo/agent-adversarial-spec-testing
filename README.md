# Adversarial Spec-Driven Testing

**A methodology for building software with AI agents that doesn't let bugs hide behind passing tests.**

---

## The problem

When an AI agent writes both code and tests, it unconsciously writes tests that confirm what the code *does*, not what it *should do*. The tests pass by construction. Bugs hide in the gap between specification and implementation — exactly the gap that a same-agent test suite cannot see.

This is the most common failure mode in AI-assisted development, and most teams don't even know it's happening. Their coverage is high, their CI is green, and their code is still wrong.

## The solution

This methodology introduces three ideas that work together to prevent it:

1. **Spec-before-code.** Every module gets a specification file that describes what the code *should* do — written from requirements, not from implementation. The spec is the referee when tests fail.

2. **Two-agent separation.** The agent that writes the code never writes the tests. A separate adversarial test agent reads the spec and function signatures — never the function bodies — and writes tests designed to find breakage, not confirm correctness.

3. **Structured failure routing.** When tests fail, every failure gets a verdict: `implementation_bug`, `test_error`, or `ambiguous`. Each verdict has exactly one resolution path. Ambiguous failures block the session and require human input — preventing the most dangerous pattern: silently adjusting tests to match buggy output.

## What's in this repo

```
methodology.md              The complete methodology (start here)

templates/
  CLAUDE.md                 Session-level rules for AI agents
  CLAUDE.project.md         Project-specific rules (fill-in-the-blanks)
  test-agent.md             Adversarial test agent definition
  check-findings.sh         Findings hook (routes test failures by verdict)
  settings.json             Claude Code hook configuration

prompts/
  01-modularize.md          Prompt 1 — Restructure repo into single-responsibility files
  02-env-separation.md      Prompt 2 — Centralise environment access, prevent prod leaks
  03-testing-infra.md       Prompt 3 — Install and configure quality gates
  03b-write-specs.md        Prompt 3b — Write spec files for every module
  04-write-tests.md         Prompt 4 — Write tests via the two-agent model

examples/
  python/                   Minimal Python example scaffolding
  typescript/               Minimal TypeScript example scaffolding (coming soon)
```

## How it works

### The prompt sequence

The methodology is applied through a sequence of five prompts, each given to an AI agent. Order matters — each prompt assumes the outputs of the previous ones exist.

| Step | Prompt | What it produces |
|------|--------|-----------------|
| 1 | Modularize | Clean directory structure, single-responsibility files |
| 2 | Environment separation | Settings module, env files, deploy scripts, pre-commit hooks |
| 3 | Testing infrastructure | Test framework, quality gates, coverage thresholds, fixtures |
| 3b | Write spec files | `docs/spec/<module>.md` for every testable module |
| 4 | Write tests | Tests written adversarially via the two-agent model |

Every prompt follows the same rhythm: **research → audit → wait for approval → implement → verify.** The agent never skips the audit.

### The two-agent model

```
┌─────────────────────┐     test brief      ┌──────────────────────┐
│  Implementation      │ ──────────────────> │  Test Agent           │
│  Agent               │                     │                       │
│  - Writes spec       │                     │  - Reads spec only    │
│  - Writes code       │                     │  - Reads signatures   │
│  - Runs quality gates│                     │  - Never reads bodies │
│  - Never writes tests│                     │  - Writes tests       │
│                      │     FINDINGS.md     │  - Writes FINDINGS.md │
│                      │ <────────────────── │  - Stops              │
└──────────┬───────────┘                     └──────────────────────┘
           │
           ▼
┌─────────────────────────────────────────────────────────┐
│  Findings Hook (check-findings.sh)                       │
│                                                          │
│  implementation_bug → fix code, re-invoke test agent     │
│  test_error         → fix test only, re-invoke           │
│  ambiguous          → BLOCK session, ask human           │
└─────────────────────────────────────────────────────────┘
```

The test agent has **restricted tools**: it can read files and run commands, but it cannot edit source files or ask the user questions. This is enforced at the agent configuration level, not by honor system.

### The ambiguity circuit breaker

The `ambiguous` verdict is the most important innovation. When a test fails and it's not clear whether the spec is wrong, the code is wrong, or the test assumption is wrong — the session **stops**. A human must decide. The agent presents three options:

1. Is the spec wrong? → Update the spec first, then fix code
2. Is the implementation wrong? → Fix the code
3. Is the test assumption wrong? → Fix the test

This prevents the single most expensive class of AI-assisted development errors: an agent confidently "fixing" a problem by making the test match the bug.

## Quick start

### For an existing project

1. Copy `templates/` into your repo root
2. Rename `templates/CLAUDE.md` → `CLAUDE.md` and customise
3. Rename `templates/CLAUDE.project.md` → `CLAUDE.project.md` and fill in your stack
4. Create `.claude/agents/test-agent.md` from the template
5. Create `.claude/hooks/check-findings.sh` from the template
6. Configure `.claude/settings.json` from the template
7. Run the prompts in order: `01-modularize.md` → `02-env-separation.md` → `03-testing-infra.md` → `03b-write-specs.md` → `04-write-tests.md`

### For a new project

1. Start with steps 1–6 above
2. Skip prompt 01 (nothing to modularize yet)
3. Run prompt 02 to create your settings module from the start
4. Run prompt 03 to install quality gates before writing features
5. For every new module: write spec → implement → run gates → write brief → invoke test agent → resolve findings

## Design principles

**Audit first, touch nothing.** Every prompt begins with research and a written audit report. The agent waits for human approval before making changes. This prevents the most expensive errors: confidently restructuring something you misunderstood.

**Verify before you implement.** Training data goes stale. Before using any external SDK or API, the agent must search the current documentation. If there's doubt, search. Stating something confidently without checking is not acceptable.

**Logging is not optional.** If it's not logged, it can't be debugged in production. Every error, external call, and state transition gets logged with actionable context. A change without log entries for new error paths is as incomplete as a change without tests.

**Environment isolation by construction.** All environment access goes through a single settings module. A pre-commit hook blocks any direct `os.environ` / `process.env` usage elsewhere. Production deploys require explicit confirmation. The default is always local.

## When is this overkill?

This methodology is designed for production systems where bugs have consequences — voice AI agents handling live calls, payment systems, infrastructure services. If you're building a weekend prototype or an internal tool that three people use, the full prompt sequence is probably more structure than you need.

That said, even for lighter projects, the two-agent testing model and spec files are cheap to adopt and catch real bugs. Start there.

## Origin

This methodology was developed at [Enera](https://enera.io) while building conversational AI voice agents for EV charging operators. It was born from a specific pain: AI agents writing tests that looked comprehensive but silently confirmed buggy implementations. The structured verdict system and adversarial test agent were the solutions that actually worked.

We open-sourced it because the problem isn't specific to voice AI or EV charging — it's inherent to any team using AI agents to write and test code. If your CI is green but your code is wrong, this is probably why.

## Contributing

We welcome contributions — especially:

- Adaptations for other AI coding tools (Cursor, Copilot, Windsurf, etc.)
- Example scaffoldings for additional stacks (Go, Rust, Java, etc.)
- Improvements to the prompt templates based on real-world usage
- Bug reports from teams who tried it and found gaps

Open an issue or PR. Keep contributions focused and well-documented — we practice what we preach.

## License

MIT. Use it, adapt it, ship better software.

---

*Built by [Enera](https://enera.io). We build automated recovery for physical hardware — agents that intercept failures proactively and guide users through resolution via phone.*
