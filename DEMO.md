# 3-minute demo video storyboard

Record the terminal at a readable font size. Keep the Geniffy dashboard or
API response visible for at least a few seconds so judges can see the memory.

## 0:00-0:20 - Problem

Show two agent runs. Agent B repeats Agent A's failed fix. Say:

> Coding agents forget between sessions. The second agent pays for the first
> agent's dead end all over again.

## 0:20-0:50 - Agent A tries and fails

Run:

```bash
GENIFFY_SPACE=demo_video ./run_demo.sh
```

Pause on Agent A: it tries `int(a / b)`, the test fails, and it saves:

> FAILED: Agent A tried 'truncate with int(a / b)' ...

## 0:50-1:10 - The memory write

Show `geniffy_memory.py` -> `remember()` -> `POST /v1/memories`.
Say:

> One durable fact, not a transcript: what was tried, that it failed, and why.

## 1:10-1:40 - Agent B starts fresh

Point out that Agent B is a separate process (`ps05_demo` line, no shared
variables). It calls `briefing()` and `context()` and prints:

> [memory] Geniffy recalls that 'truncate with int(a / b)' already failed -> skipping it

This is the "return" moment: a new session retrieves the old context.

## 1:40-2:10 - Continue and pass

Agent B applies `a / b`, the test prints `PASS`, and it saves the handoff:

> SUCCESS: Agent B fixed safe_div with 'true division with a / b'. Handoff: ...

## 2:10-2:40 - Show the memory layer

Show `geniffy_memory.py` and the Geniffy space in the dashboard (or the
`/v1/briefing` response). Mention:

- `POST /v1/memories` to save
- `POST /v1/briefing` / `POST /v1/context` to retrieve
- `X-Geniffy-Space` keeps each project isolated

## 2:40-3:00 - Why it matters

> This is a small demo, but the protocol is general: any coding agent can
> write one fact after each attempt and read a briefing before the next one.
> Shared memory turns isolated sessions into one continuous project.

End with the repo URL and the Buildathon track name.
