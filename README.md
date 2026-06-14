# Data-Cleaning Loop — a hands-on loop-engineering demo

A minimal, self-contained example of **loop engineering**: instead of prompting
an AI agent turn by turn to clean a messy dataset, you define *what "clean"
means* once, and a loop drives the agent until the data verifiably meets that
definition — with no further prompting from you.

> Loop engineering is the shift from *being* the person who prompts the agent to
> *designing the system* that prompts it. The unit of work moves from the prompt
> to the loop. (Concept popularized by Addy Osmani, Peter Steinberger, and
> Anthropic's Boris Cherny, June 2026.)

## What it does

Given `data/detections_raw.csv` — 485 rows of deliberately messy thermal-camera
detection logs (duplicates, inconsistent label casing, out-of-vocabulary labels,
three different timestamp formats, mixed confidence representations, and a few
negative-coordinate sensor glitches) — the loop:

1. invokes a coding agent (Claude Code) with a goal,
2. lets it inspect the data and write a `clean.py`,
3. runs a **verifier** that checks the output against 8 data-quality rules,
4. on failure, feeds the failures back and re-invokes the agent,
5. stops when all 8 checks pass, the attempt budget runs out, or it gets stuck.

You run one command. You prompt zero times.

## The three files that make a loop

| File | Role | Plain meaning |
|---|---|---|
| `GOAL.md` | the goal | *what* to achieve (destination, not route) |
| `validate.py` | the verifier | *how we'll know* it's done — 8 machine-checkable checks |
| `loop.sh` | the loop + guardrails | *who tries, how many times, and when to quit* |

`make_messy.py` generates the raw CSV (included for reproducibility). After a
run you'll also see the agent's output: `clean.py`, `data/detections_clean.csv`,
and `loop_log.txt` (the full trajectory).

## Run it

Requires [Claude Code](https://www.claude.com/product/claude-code) (installed and
logged in) and Python with pandas.

```bash
pip install pandas
chmod +x loop.sh
./loop.sh
```

Then inspect what happened:

```bash
python3 validate.py          # confirm 8/8 checks pass
cat loop_log.txt             # read the agent's trajectory
head data/detections_clean.csv
```

## The interesting part: verifier design

The hard, non-delegable skill in loop engineering isn't writing the loop — it's
writing a verifier the agent can't satisfy in ways you didn't intend. Two
examples baked into this project:

- **`row count >= 400`** — without this check, the agent could "pass" the
  "no duplicates / no nulls" rules by simply deleting every problematic row.
  The floor forces it to actually fix the data, not delete it.
- **per-rule checks, not an aggregate score** — each quality dimension is
  checked independently so the agent can't trade a good score on one against a
  collapse on another.

Try breaking it: remove the row-count check and watch whether the agent starts
winning by dropping rows. That's reward hacking, in miniature.

## Honest framing

This is a *hand-built* loop. Tools like Claude Code's `/goal` and Codex
Automations now ship this shape out of the box. Building it by hand is the
point — once you've wired the goal / verifier / loop yourself, the productized
versions stop looking like magic.

## License

MIT — do whatever you like with it.
