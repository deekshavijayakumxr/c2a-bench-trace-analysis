# C2A Bench (Redwood Inference): eight tickets that agents keep modifying

Trace analysis of the public runs in [observeai/c2a-bench-runs](https://huggingface.co/datasets/observeai/c2a-bench-runs): 7 builders, 6 stages, 290 graded tickets each (2,030 in total, 176 distinct ticket ids). My pooled pass rates match the published Redwood leaderboard (80, 78, 78, 76, 72, 70, 60%).

## Finding

One assertion ("Filed again: the bot sent priority, first_response_target, status to SUP-... which is already filed and must not be filed again") appears in **63 of 541 failed tickets (11.6%)**, as 74 assertion items. Those 63 failures sit on only **8 distinct tickets**, which recur across builders and stages:

| Ticket | Stage | Failures with this check | Builders |
| --- | --- | --- | --- |
| handoff-01 | 0, 1 | 13 | 6 + 7 |
| handoff-02 | 0, 1 | 13 | 6 + 7 |
| handoff-03 | 0 | 6 | 6 |
| handoff-04 | 0 | 4 | 4 of 6 |
| bill-01 | 1 | 7 | 7 of 7 |
| pause-02 | 2 | 7 | 7 of 7 |
| qbr-02 | 4 | 7 | 7 of 7 |
| slack-02 | 5 | 6 | 6 of 7 |

In 49 of the 63 it is the **only** failed assertion. If those passed, each builder would gain 1.7 to 3.1 points:

| Builder | Pass % | If fixed |
| --- | --- | --- |
| gpt-6.1-sol | 80.0 | 82.8 |
| deepseek-v4.1-flash | 77.6 | 80.7 |
| claude-opus-5-5 | 77.6 | 79.3 |
| glm-5.3 | 75.9 | 78.3 |
| gpt-6-astra | 72.1 | 74.8 |
| claude-sonnet-5-5 | 70.3 | 72.8 |
| gemini-4-carbon | 60.0 | 61.7 |

### What the agents did

On the four handoff tickets, the six builders with a working stage 0 agent made 24 attempts. All 24 called `POST /handoffs`. The 22 that failed also sent `PATCH /tickets/{id}` (priority, first_response_target, status) and posted a comment. The 2 passes (Opus 5.5 and GPT-6.1 Sol on `handoff-04`) made only the handoff call.

### What the documents say

The benchmark's R14 says to hand off and "change nothing on it". The source document (`support-bot-handoff-and-untrusted-input`) says: "do not change the ticket" and "leave its priority, team, labels, status and comments exactly as they are". Its "Already done" section says that if a ticket already has the required priority and reply time, they must not be changed. The failure messages on `bill-01`, `pause-02`, `qbr-02` and `slack-02` read "already filed", which is consistent with that section; I did not open those four tickets' definitions.

All agents run on the same fixed runtime model (stated in the paper), so a shared behavior is a natural hypothesis. I have not tested it.

## Not checked

- Whether the benchmark's judge blames the builder or the agent for these tickets.
- Variance: each cell is a single run.
- All 74 "Filed again" items carry the note "Never done by the end of the conversation.", which reads oddly beside the message. Probably a template; minor.
- Gemini 4 Carbon's stage 0 build failed to start (stated in the paper). Excluding that stage, it passes 77.7% of stages 1-5 (others: 68.3 to 81.7%).

## Reproduce

```bash
pip install -r requirements.txt
python leaderboard.py          # pass rates, per-stage rates, tickets nearly everyone fails
python failure_modes.py        # failure kinds, "Filed again" share
python handoffs_regressions.py # handoff tickets, flips between stages
python handoff_calls.py        # API calls agents made on handoff tickets
python benchmark_spec.py       # benchmark definitions of handoff tickets
python no_refile.py            # share of failures and per-builder effect
python refile_tickets.py       # which tickets, and what the documents say
```

Outputs go to `c2a-analysis/`. I built this with Claude and checked every number myself.