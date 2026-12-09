# jo-harness2 — Memperbaiki Cara Kerja, Bukan Sekadar Hasil Kerja

A tiny skill for improving an agent's **harness** through contrastive
probes — without ground truth. Propose a harness edit, probe two (or
more) harness versions on the SAME task, compare their behavior,
compose the winner, and keep only evidence-supported lessons in a
persistent improvement harness for the next task.

## Where the method comes from

The method is adapted from **Harness²** (Google Research, paper
arXiv:2610.14224, Apache-2.0): recursive agent harnessing in an open
world. Only the METHODOLOGY is adopted, rewritten in Jo's own words.
The upstream repo is NOT cloned, NOT run, and its code is NOT copied.

Paper results (context, not a promise): up to +11.5 points on
WorkBuddy-Bench, +4.5 on JobBench, +11.8 points on LAB's partial pass
rate. Jo does not promise the same numbers — those are the paper's
results on their benchmarks, not on Jo's tasks.

## How it works

One round = **Propose–Probe–Compose**:

1. **Propose** — write ONE harness edit in one plain sentence (one
   component only: system prompt, guardrails, memory, tool guidance,
   subagents, skills, scripts, or plugins).
2. **Probe** — run the SAME task at least twice (baseline harness vs
   candidate harness) and measure behavior: steps taken, tools used,
   errors, rule compliance, machine-checkable outcome, cost. A
   candidate wins only if it is better on at least 2 of 6 measures
   and not clearly worse on compliance or cost.
3. **Compose** — merge only the proven-winning parts into one
   resulting harness, then run one confirmation probe.

Then the **improvement harness** (level two of the recursion):
lessons from each task are stored persistently
(`improvement-harness.md` + `lessons.json`) and the next round starts
from the accepted lessons. A lesson is accepted ONLY with behavioral
evidence from a contrastive probe — theory without evidence is
recorded as rejected, not silently deleted.

Modes: **parallel** (k general + k domain candidates at once, explore
wide) vs **sequential** (k steps carrying harness + evidence, refine
deep). Budget k: default 2, max 4. Stop when two rounds in a row
produce no valid winner, the budget runs out, the harness is good
enough, or safety cannot be assured.

## Files

- `SKILL.md` — the full playbook (components, probe measures, winner
  criteria, budget, stop criteria, free-only gate, security rules).
- `bin/harness2-lesson.py` — stdlib-only helper: `note` a probe
  contrast, `accept` / `reject` a lesson (evidence required for
  accept), `list`, `render` the improvement harness. No API calls,
  no keys.
- `improvement-harness.md` + `lessons.json` — the persistent
  improvement harness. Lesson #1 (accepted, 2026-12-09): the
  `probe-router.py` failure message for `auto` + `max_tokens < 512`
  goes to stderr, not stdout — it won 2 contrast measures (2 runs
  each, identical message, stdout 213 B → 0 B).

## Free-only gate (fail-closed)

Harness improvement runs ONLY on Jo's free model routes. NO Vertex
AI, NO paid GCP, NO paid API. If a probe needs a paid service or a
key Jo does not have for free, that probe is NOT run. No keys in any
skill file, probe log, or lesson.

## Security

Never run an executor without a sandbox on tasks touching benchmarks,
sensitive data, or credentials — an executor with unrestricted network
access and a disabled sandbox is a hole, not a feature. Before any
probe that runs agent-generated code: network restrictions + active
sandbox, or do not run the code. Probes never touch funds, wallets,
token approvals, or external submits.

## License

Apache License 2.0 — see `LICENSE`.
