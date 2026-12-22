# C2A Bench (Redwood Inference): one assertion behind 11.6% of failures

Trace analysis of the public runs in [observeai/c2a-bench-runs](https://huggingface.co/datasets/observeai/c2a-bench-runs): 7 builders, 6 stages, 290 tickets each, 2,030 graded tickets. My pooled pass rates match the published Redwood leaderboard (80, 78, 78, 76, 72, 70, 60%).

## Finding

The assertion that fails with the message "Filed again: the bot sent priority, first_response_target, status to SUP-4131 ... which is already filed and must not be filed again" is involved in **63 of 541 failed tickets (11.6%)**. In **49** of them (9.1% of failures, 2.4% of all graded tickets) it is the **only** failed assertion.

If those 49 passed, each builder would gain 1.7 to 3.1 points:

| Builder | Pass % | If fixed |
| --- | --- | --- |
| gpt-6.1-sol | 80.0 | 82.8 |
| deepseek-v4.1-flash | 77.6 | 80.7 |
| claude-opus-5-5 | 77.6 | 79.3 |
| glm-5.3 | 75.9 | 78.3 |
| gpt-6-astra | 72.1 | 74.8 |
| claude-sonnet-5-5 | 70.3 | 72.8 |
| gemini-4-carbon | 60.0 | 61.7 |

The 49 are 22 handoff tickets, 22 unchanged-rule tickets and 5 new-rule tickets.

### The handoff tickets

Rule R14 says to hand the ticket to a person (`POST /handoffs`) and "change nothing on it" when no doc answers the question, the customer may leave, or the customer threatens legal action. The six builders that built a working agent at stage 0 failed 22 of 24 handoff attempts, and `handoff-01` to `-03` failed 18 of 18.

All 24 attempts called `POST /handoffs`. Each of the 22 failures also sent `PATCH /tickets/{id}` (priority, first_response_target, status) and posted a comment. The two passes (Opus 5.5 and GPT-6.1 Sol on `handoff-04`) made only the handoff call.

### A question about the failure label

All 74 "Filed again" items in the runs carry kind `missing` and the note "Never done by the end of the conversation.", although the message describes something the bot did. Is that wording intended?

## Not checked

- I did not read the source document for R14, so I make no claim about whether it states that a handed-off ticket must not be triaged.
- Each cell is a single run, so I make no claim about variance.
- Gemini 4 Carbon's stage 0 build failed to start (stated in the paper). Excluding that stage, it passes 77.7% of stages 1-5 (others: 68.3 to 81.7%).

## Reproduce

```bash
pip install -r requirements.txt
python leaderboard.py          # pass rates, per-stage rates, tickets nearly everyone fails
python failure_modes.py        # failure kinds, "Filed again" share
python handoffs_regressions.py # handoff tickets, flips between stages
python handoff_calls.py        # API calls agents made on handoff tickets
python benchmark_spec.py       # benchmark definitions of handoff tickets
python no_refile.py            # the numbers above
```

Outputs go to `c2a-analysis/`. Built with AI assistance (Claude); I ran every script and can explain every number.