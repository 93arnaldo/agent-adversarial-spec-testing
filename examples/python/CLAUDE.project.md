# CLAUDE.project.md — Voice Agent Example

Project-specific rules. Read alongside `CLAUDE.md`.

---

## Stack

Python 3.11+ · uv · LiveKit Agents SDK 1.x · Deepgram STT · OpenAI LLM · ElevenLabs TTS · httpx

---

## Quality gates

```
uv run test        # unit tests with coverage
uv run lint        # ruff
uv run typecheck   # mypy
uv run validate    # typecheck + lint + test — run before pushing
```

**Ruff PT rules block:** `pytest.raises()` without `match=` · `assert a and b`
· `assert x is not None` as sole assertion.

Coverage target: 100% branch. `fail_under` is ratcheted up as tests land.

---

## Environment safety

- **Default is LOCAL.** Never assume staging or production unless explicitly instructed.
- **All env access via `config/settings.py`.** Never call `os.environ`/`os.getenv` directly.
- **LiveKit.** Never connect to production LiveKit Cloud locally or in tests.
- **Charger API.** Tests use `respx` to mock all HTTP calls. No real API calls in unit tests.
- **Demo mode.** `DEMO_MODE=true` overrides routing to demo scenario.
- **Production deploys.** Require `CONFIRM_PROD=yes` set explicitly.
