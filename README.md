# AI Launch People Protection Lab

By Aventure Cloud

A fictional, offline, standard-library-only Python lab for protecting people
when an AI system helps make decisions about them: measure group selection
rates, tell people AI is used, keep a real human in the loop, give an appeal
path, and explain adverse actions with specific reasons.

**Not legal advice.** The four-fifths rule here is a screening heuristic: a
ratio below 0.80 is a prompt to investigate, not proof of discrimination,
and passing it is not proof of fairness. Real duties depend on the decision,
the sector, and the jurisdiction.

## What it checks

- **Bias by group** — selection rate per group and each group's ratio to the
  highest rate (the four-fifths / 80% screen), with small-sample warnings
  because ratios from tiny groups are unstable.
- **AI notice** — AI use disclosed, purpose, data used, human contact,
  plain language.
- **Human review** — named reviewer who can actually override, before the
  decision takes effect, with time, training, and the underlying data. A
  reviewer who cannot override is a rubber stamp and fails the gate.
- **Appeal path** — channel, deadline, independent reviewer, no-retaliation,
  response time. Usable only with a channel and an independent reviewer.
- **Adverse-action reasons** — at least two specific principal reasons;
  generic text such as "model score" fails. Data sources disclosed and a
  correction path for wrong data are required for completeness.
- **Combined gate** — READY / REVIEW / PAUSE. A flagged four-fifths screen
  without effective review or a usable appeal pauses; with controls in
  place it is REVIEW (investigate). High-impact use without notice, review,
  or appeal pauses, as do incomplete adverse-action reasons.

## Run it

```bash
python3 scripts/demo.py
python3 scripts/eval_gate.py
~/.local/bin/uv run --with pytest python -m pytest -q
```

## Honest limits

- Offline simulation on fictional groups; no real people, decisions, or data.
- Selection-rate math is exact, but fairness is not: this lab does not test
  statistical significance, proxy variables, label quality, or whether the
  underlying criteria are job- or decision-relevant.
- Completeness checklists verify that controls are recorded, not that they
  work well in practice.

## Layout

- `peoplelab/core.py` — rates, four-fifths screen, notice/review/appeal
  gates, adverse-action reasons, combined gate
- `peoplelab/fixtures.py` — fictional scenarios
- `scripts/demo.py`, `scripts/eval_gate.py`
- `tests/test_peoplelab.py`
