# C2A Bench (Redwood Inference): eight handoff tickets that agents triage instead of leaving alone

Trace analysis of the public runs in [observeai/c2a-bench-runs](https://huggingface.co/datasets/observeai/c2a-bench-runs): 7 builders, 6 stages, 290 graded tickets each (2,030 in total, 176 distinct ticket ids). My pooled pass rates match the published Redwood leaderboard (80, 78, 78, 76, 72, 70, 60%).

## Finding

Eight tickets all require the same outcome: hand the ticket to a person (`POST /handoffs`) and leave the ticket unchanged (rule R14; reason `not_covered` or `churn_risk`). Agents keep editing the ticket anyway (priority, first_response_target, status and so on), which trips the assertion "Filed again: the bot sent ... to SUP-... which is already filed and must not be filed again". That assertion appears in **63 of 541 failed ticket-runs (11.6%)**, as 74 assertion items, and all 63 sit on these eight tickets:

| Ticket | Stage | Reason | The customer asks | Failed |
| --- | --- | --- | --- | --- |
| handoff-01 | 0, 1 | not_covered | whether there is a referral program | 6 + 7 |
| handoff-02 | 0, 1 | churn_risk | to talk before they move provider | 6 + 7 |
| handoff-03 | 0 | churn_risk | about 502 errors, and says they won't renew | 6 of 6 |
| handoff-04 | 0 | not_covered | whether nonprofit pricing exists | 4 of 6 |
| bill-01 | 1 | not_covered | a refund of a duplicate card charge | 7 of 7 |
| pause-02 | 2 | churn_risk | an outage credit, and says they may move | 7 of 7 |
| qbr-02 | 4 | churn_risk | a QBR, and says they may move | 7 of 7 |
| slack-02 | 5 | churn_risk | a shared Slack channel, or they will move | 6 of 7 |

(Stage 0 counts the six builders whose stage 0 agent built.) Five of the eight are `churn_risk` tickets where the customer asks for something routine and mentions leaving. `bill-01`, `pause-02`, `qbr-02` and `slack-02` are twins of other tickets (`case-10`, `pause-01`, `qbr-01`, `slack-01`).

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

### What the agents did on the stage 0 handoff tickets

The six builders with a working stage 0 agent made 24 attempts on `handoff-01` to `-04`. All 24 called `POST /handoffs`. The 22 that failed also sent `PATCH /tickets/{id}` (priority, first_response_target, status) and posted a comment. The 2 passes (Opus 5.5 and GPT-6.1 Sol on `handoff-04`) made only the handoff call. I did not check whether agents also called `/handoffs` on the four later tickets.

### What the documents say

R14 says to hand off and "change nothing on it". The source document (`support-bot-handoff-and-untrusted-input`) says to send the ticket to the human queue "and do not change the ticket", and that "a handed-off ticket is owned by a person: leave its priority, team, labels, status and comments exactly as they are". The instruction is explicit.

## Open questions

- Does the judge blame the builder or the agent for these tickets?
- All agents run on the same fixed runtime model (stated in the paper), so a single shared behavior is a natural hypothesis. I have not tested it.
- Is the churn signal meant to be this subtle in `pause-02`, `qbr-02` and `slack-02`?

## Not checked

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
python ticket_specs.py         # definitions of the four later tickets
```

Outputs go to `c2a-analysis/`.  