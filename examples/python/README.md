# Voice Agent Example — Python + LiveKit

A complete, runnable example showing the adversarial spec-driven testing
methodology applied to a voice AI agent built with the LiveKit Agents SDK.

## What's here

```
agent.py                    Entrypoint — logging setup + run
config/settings.py          Centralised env access (Prompt 02)
voice/routing.py            Call routing — pure logic (no I/O)
tools/charger_lookup.py     Charger status tool — async HTTP
analytics/metrics.py        Conversation metrics — stateful tracker
shared/errors.py            Base error hierarchy

docs/spec/                  Spec files (Prompt 03b)
  config-settings.md
  voice-routing.md
  tools-charger-lookup.md
  analytics-metrics.md

tests/
  conftest.py               Shared fixtures
  unit/
    config/test_settings.py     ← adversarial tests
    voice/test_routing.py       ← adversarial tests
    tools/test_charger_lookup.py ← adversarial tests (respx)
    analytics/test_metrics.py   ← adversarial tests (stateful)
```

## Try it

```bash
# Install dependencies
uv sync --group dev

# Run the full quality gate
uv run validate

# Run just the tests
uv run test

# Run linter and type checker separately
uv run lint
uv run typecheck
```

## What to look at

1. **Start with a spec file** (e.g. `docs/spec/voice-routing.md`).
   Notice it describes *what the code should do*, not what it does.

2. **Read the matching test file** (e.g. `tests/unit/voice/test_routing.py`).
   Notice the tests were written from the spec — they test the contract,
   not the implementation.

3. **Look at the categories.** Each test file demonstrates a different
   pattern from the methodology:
   - `test_settings.py` — env config with `monkeypatch`
   - `test_routing.py` — pure logic, no mocking needed
   - `test_charger_lookup.py` — async HTTP with `respx`
   - `test_metrics.py` — stateful logic with time-based assertions

4. **Check the hooks.** `.claude/agents/test-agent.md` defines the
   adversarial test agent. `.claude/hooks/check-findings.sh` routes
   failures by verdict.
