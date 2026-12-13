#!/usr/bin/env python3
"""Two demo coding agents that share project memory through Geniffy.

Agent A runs in one process, tries a fix, fails, and saves the failure.
Agent B runs in a NEW process (fresh context), recalls the failure from
Geniffy, avoids the dead end, applies the working fix, and saves a handoff.
"""

import argparse
import subprocess
import sys
from pathlib import Path

from geniffy_memory import GeniffyMemory

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "target" / "calc.py"
TEST = ROOT / "target" / "test_calc.py"
TASK = "Fix safe_div in target/calc.py so the test passes: safe_div(7, 2) must return 3.5"

ORIGINAL = """def safe_div(a, b):
    return a // b
"""

FIXES = [
    {
        "name": "truncate with int(a / b)",
        "old": "return a // b",
        "new": "return int(a / b)",
        "why": "int(a / b) still truncates 3.5 to 3, so the test keeps failing",
        "skip_if": ["truncat", "int(a / b)"],
    },
    {
        "name": "true division with a / b",
        "old": "return a // b",
        "new": "return a / b",
        "why": "a / b returns 3.5, which is exactly what the test expects",
        "skip_if": ["true division", "return a / b"],
    },
]


def run_test():
    proc = subprocess.run(
        [sys.executable, str(TEST)],
        cwd=str(TARGET.parent),
        capture_output=True,
        text=True,
    )
    output = (proc.stdout + proc.stderr).strip()
    return proc.returncode == 0, output


def choose_fix(briefing):
    low = briefing.lower()
    for fix in FIXES:
        hit = next((m for m in fix["skip_if"] if m in low), None)
        if hit:
            print(f"[memory] Geniffy recalls that '{fix['name']}' already failed -> skipping it")
            continue
        return fix
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--agent", required=True, choices=["A", "B"])
    args = ap.parse_args()

    mem = GeniffyMemory()
    print(f"=== Agent {args.agent} | fresh process | Geniffy space: {mem.space} ===")

    briefing = mem.briefing(TASK)
    recalled = mem.context("What has been tried on safe_div?")
    memory_text = "\n".join(part for part in (briefing, recalled) if part).strip()
    print("\n[briefing from Geniffy]")
    print(memory_text or "(no project memory yet)")

    fix = choose_fix(memory_text)
    if fix is None:
        print("\n[stop] every known fix is recorded as failed; a human should step in.")
        return 2

    print(f"\n[decision] trying: {fix['name']}")
    TARGET.write_text(ORIGINAL)  # simulate a fresh checkout
    src = TARGET.read_text()
    TARGET.write_text(src.replace(fix["old"], fix["new"], 1))

    ok, output = run_test()
    last = output.splitlines()[-1] if output else ""
    print(f"[test] {'PASS' if ok else 'FAIL'}: {last}")

    if ok:
        note = (
            f"SUCCESS: Agent {args.agent} fixed safe_div with '{fix['name']}'. "
            "Handoff: run target/test_calc.py; do not repeat earlier failed attempts."
        )
    else:
        note = (
            f"FAILED: Agent {args.agent} tried '{fix['name']}' on safe_div; "
            f"the test still failed because {fix['why']}. Do not repeat this fix."
        )

    mem.remember(note)
    print(f"\n[saved to Geniffy] {note}")

    # Wait until the memory is searchable so the next agent can recall it immediately.
    needle = "FAILED" if not ok else "SUCCESS"
    recalled = mem.wait_until_recalled(needle, "What has been tried on safe_div?", timeout=60)
    print(f"[recall check] {'ok' if needle.lower() in recalled.lower() else 'not visible yet'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
