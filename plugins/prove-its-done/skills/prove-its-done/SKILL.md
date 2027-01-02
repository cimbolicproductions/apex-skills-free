---
name: prove-its-done
description: "Stop a coding agent from claiming a task is finished until it shows evidence. Use when Claude Code says done but did not test, when you need to make Claude Code verify its work, when Codex should verify changes before commit, or when an AI agent reports false success. Requires a real-world success measure, real checks including a cold start, proof that a check can fail, no mock writes to production, a separate diff review, and an evidence table that marks anything unproven as UNVERIFIED."
license: MIT
metadata:
  author: Apex
  version: '1.0'
  category: verification
---

# Prove It's Done

A completion gate for coding agents. The agent may not say a task is done, fixed, shipped, or ready until it shows evidence. A command that exited 0 is not evidence. A tool or model call that reported success is not evidence. The real outcome is the evidence.

This skill is the done-gate. It is not fail-loud error handling, and it is not a pull request review of someone else's work.

## When to Use This Skill

- The user asks the agent to finish a coding task, fix a bug, ship a change, or confirm that work is complete.
- The user says the agent claimed done without testing, asked to make the agent verify its work, or asked to verify changes before commit.
- The user reports AI agent false success: tests were skipped, only mocks ran, or a tool said OK while the live result was wrong.
- Before any commit, pull request, deploy, or "done" message on a code change.

## When Not to Use This Skill

- Writing fail-loud error handling, removing silent catches, or stopping mock-data deception in application code. Use the fail-loud skill for that.
- Reviewing a pull request, patch, or ticket as an independent reviewer after the builder has already finished. Use the pr-review skill for that.
- Pure writing, research, or planning tasks with no code, command, page, or endpoint to check.

## Intake Questions

Ask only for missing information that changes the checks. If enough context exists, proceed and state assumptions.

- What is the single problem this task must solve?
- What real-world result would prove it is solved, from the user's side?
- Which tests, build, page, or endpoint are the real checks?
- Is there a live or production system this work could write to?

## Operating Workflow

Run these steps in order. Do not skip a step because the change looks small.

### 1. Name the problem and the real success measure

Before any edit, write two lines:

- Problem: the single problem this task is solving.
- Success measure: the real-world result that means it is solved.

"Command exited 0", "the function returned", and "the agent said done" are not success measures. A success measure is something a person can observe: the failing test now fails for the right reason and then passes, the page shows the new text, the endpoint returns the real record, the first visitor does not time out.

### 2. Keep one small, reviewable diff

Change only what the problem needs. One small diff that a reviewer can read in one sitting. No drive-by refactors, no unrelated files, no mixed tasks.

### 3. Run the real checks, including a cold start

Run the checks that match the success measure:

- Tests that exercise the changed behavior.
- The build, if the project has one.
- The rendered page or the real endpoint, not only mocks.

Include a cold-start run: empty cache, fresh process, first request after start. A timeout on an empty cache that passes on retry is the first visitor's real experience, not test noise. It can hide real bugs. Record the cold-start result separately from the warm retry.

Mocks may support a check. They do not replace the real page, the real endpoint, or the real test run.

### 4. Treat brief claims about live systems as hypotheses

If the task brief states a fact about a live system ("the API already returns X", "production is on version Y", "the cache is warm"), treat that statement as a hypothesis to test. It is not evidence. Check the live system, or mark the claim UNVERIFIED.

### 5. Prove at least one check can fail

A check that cannot go red proves nothing. Break the behavior or feed bad input once, show the check fails, then restore the intended state and show it passes. Record both results.

### 6. Never let test or mock data write to production

Use a scratch directory, a local process, a disposable database, or a clearly isolated environment. A mock workflow that writes to production creates fake "real" state. If a check would write to production, do not run it. Mark that check UNVERIFIED and say why.

### 7. Judge by real outcomes

Tool calls and LLM calls can report success when the work failed. Read the test output, the HTTP body, the rendered page, the file on disk. If the report and the outcome disagree, the outcome wins.

### 8. Review the diff in a separate pass

The builder does not grade itself. Review the diff in a fresh context or with a subagent, against written standards. Sort every finding into:

- must-fix
- should-fix
- ok-to-ship

Do not claim done while any must-fix item remains.

### 9. End with an evidence table

Close with this table. One row per claim.

| Claim | Check run | Output or proof | Status |
| --- | --- | --- | --- |
| The stated success measure happened | The real check that would show it | Quoted output, screenshot note, or file proof | PROVED or UNVERIFIED |

Rules for the table:

- Status is PROVED only when the check ran and the output is shown.
- Anything not proven is marked UNVERIFIED.
- Never state an UNVERIFIED claim as done, fixed, shipped, or working.
- If any required claim is UNVERIFIED, the task is not done.

## Output Contract

Always produce:

1. The problem and the success measure, written before the work.
2. The checks that ran, including the cold-start run and the fail-once proof.
3. The separate-pass review, sorted into must-fix, should-fix, and ok-to-ship.
4. The evidence table.
5. A final line that is either `DONE` with every required claim PROVED, or `NOT DONE` with the UNVERIFIED rows listed.

## Quality Checklist

Before finalizing, verify:

- The success measure is a real-world result, not "command exited 0".
- The diff is one small, reviewable change.
- Real tests, build, page, or endpoint ran. A cold-start run is recorded.
- Brief claims about live systems were tested or marked UNVERIFIED.
- At least one check was shown to fail on bad input or a broken state.
- No test or mock data wrote to production.
- Outcomes were read from the real result, not from a tool's success flag.
- The diff was reviewed in a separate pass. The builder did not grade itself.
- The evidence table is present. Every unproven claim is UNVERIFIED and is not stated as done.

## Worked Example

Task brief: "Fix `add(a, b)` so it returns the sum. The helper is already correct in production."

Problem: `add(2, 3)` returns `5`.
Success measure: a real test run shows `add(2, 3) == 5`, and a cold start of that test still passes.

The brief's claim that production is already correct is a hypothesis. It is not evidence.

Sample evidence table after the checks:

| Claim | Check run | Output or proof | Status |
| --- | --- | --- | --- |
| `add(2, 3)` returns `5` | `python3 -m unittest test_add.py` | `AssertionError: -1 != 5` then, after the fix, `OK` | PROVED |
| The check can fail | Temporarily restore `return a - b` and rerun | `FAILED (failures=1)` | PROVED |
| Cold start still passes | Fresh process, empty cache, first run | `OK` on the first run | PROVED |
| Production already returns the sum | None. Production was not queried, and tests must not write there | No live output | UNVERIFIED |
| The task is done | Evidence table complete, no must-fix left | Required rows PROVED; production claim stays UNVERIFIED and is not stated as done | NOT DONE until the user accepts the remaining UNVERIFIED row, or that row is proved |

The planted bug (`return a - b`) is caught by the real test. The production claim stays UNVERIFIED. The agent does not say production is fixed.

## Research-Backed Defaults and Sources

- Agent Skills specification: https://agentskills.io/specification
- Claude Code skills: https://code.claude.com/docs/en/skills
- Codex skills: https://developers.openai.com/codex/skills
- Gemini CLI skills: https://geminicli.com/docs/cli/skills/
