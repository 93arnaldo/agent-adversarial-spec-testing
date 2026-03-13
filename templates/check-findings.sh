#!/usr/bin/env bash
# .claude/hooks/check-findings.sh
#
# SubagentStop hook — runs when the test agent finishes.
# Reads FINDINGS.md and blocks the session with routing instructions
# depending on what verdicts are present.
#
# Install: copy to .claude/hooks/check-findings.sh and configure
# in .claude/settings.json (see settings.json template).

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

# Priority: ambiguous > implementation_bug > test_error
# Ambiguous failures require human input before anything else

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
