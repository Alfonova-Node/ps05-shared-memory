# PS-05: Shared Memory for Coding Agents

Repo: <https://github.com/Alfonova-Node/ps05-shared-memory>

Two coding agents hand off a debugging task through **Geniffy** as their shared
memory layer. Agent A tries a fix, fails, and writes the failure to Geniffy.
Agent B starts in a **brand-new process with no chat history**, recalls the
failure, skips the dead end, applies the working fix, and records the handoff.

This is the "save -> return (new session / another agent) -> retrieve -> continue"
loop that the Buildathon requires, running end to end.

## The problem

Coding agents forget. A second agent (or the same agent in a new session)
repeats the same failed fix, burns tokens, and sometimes makes the diff worse.
Passing the whole chat transcript around is expensive and does not scale.

## The fix

A small, explicit memory protocol on top of Geniffy:

1. **Before acting**, an agent asks Geniffy for a cue-specific briefing:
   "Fix safe_div ...".
2. **After acting**, the agent saves one durable fact: what it tried, whether
   it worked, and why.
3. The next agent starts fresh, reads the briefing, and continues from there.

## Where Geniffy is used

Geniffy is not a side feature here; it is the only channel between the two
agents.

- [`geniffy_memory.py`](./geniffy_memory.py) - every Geniffy API call:
  `remember()` -> `POST /v1/memories`, `briefing()` -> `POST /v1/briefing`,
  `context()` -> `POST /v1/context`, plus `wait_until_recalled()`.
- [`agent.py`](./agent.py) - calls the memory layer before choosing a fix and
  after running the test. `choose_fix()` reads the recalled text and skips any
  fix Geniffy says already failed.
- [`run_demo.sh`](./run_demo.sh) - runs Agent A and Agent B as **separate
  processes** and gives each run a fresh Geniffy space.

## Demo

```text
$ ./run_demo.sh
Geniffy space for this run: ps05_demo_run2

=== Agent A | fresh process | Geniffy space: ps05_demo_run2 ===

[briefing from Geniffy]
There is nothing stored about this yet. Say so rather than guessing.

[decision] trying: truncate with int(a / b)
[test] FAIL: AssertionError: expected 3.5, got 3

[saved to Geniffy] FAILED: Agent A tried 'truncate with int(a / b)' on safe_div; ...

=== Agent B | fresh process | Geniffy space: ps05_demo_run2 ===

[briefing from Geniffy]
- [2026-12-13T16:54:54Z] The user: FAILED: Agent A tried 'truncate with int(a / b)' ...

[memory] Geniffy recalls that 'truncate with int(a / b)' already failed -> skipping it

[decision] trying: true division with a / b
[test] PASS: PASS: safe_div(7, 2) == 3.5

[saved to Geniffy] SUCCESS: Agent B fixed safe_div with 'true division with a / b'. ...
```

If you delete the Geniffy calls, Agent B repeats Agent A's exact failed fix.
That is the point of the demo.

## Quickstart

Requirements: Python 3.9+ and a Geniffy account. No third-party packages.

```bash
cp .env.example .env
# put your key from https://geniffy.com/app/api/keys into .env
./run_demo.sh
```

Optional: pick the space yourself.

```bash
GENIFFY_SPACE=my_project ./run_demo.sh
```

The demo creates a throwaway space per run (`ps05_demo_<timestamp>`), so
"forgetting" a run is just dropping that space. To reuse a space, set
`GENIFFY_SPACE` explicitly.

## Project layout

```text
.
├── agent.py             # the two agents (A and B) and their decision loop
├── geniffy_memory.py    # Geniffy REST client (the memory layer)
├── run_demo.sh          # runs A, then B in a separate process
├── target/
│   ├── calc.py          # the buggy file (fresh checkout each agent run)
│   └── test_calc.py     # the failing test
├── DEMO.md              # 3-minute video storyboard
├── SUBMISSION.md        # Buildathon submission checklist
└── .env.example
```

## Why this fits PS-05

- **Shared memory**: both agents read and write the same Geniffy space.
- **Session boundary**: Agent B is a new OS process; nothing is passed in
  memory, only through Geniffy.
- **Continue**: Agent B uses the recalled failure to choose a different fix.
- **Small and auditable**: one memory module, one agent loop, no hidden state.
