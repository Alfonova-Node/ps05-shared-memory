#!/usr/bin/env python3
"""Build the narrated 3-minute demo video from narration.txt + narration.ogg."""

import subprocess
import tempfile
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
W, H, FPS = 1280, 720, 2
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

f_body = ImageFont.truetype(FONT, 24)
f_small = ImageFont.truetype(FONT, 16)
f_title = ImageFont.truetype(FONT_B, 42)
f_head = ImageFont.truetype(FONT_B, 20)

SLIDES = [
    ("Coding agents forget", [
        "A new session starts blank.",
        "The next agent repeats the same failed fix,",
        "burns tokens, and sometimes makes the diff worse.",
        "Passing the whole transcript around does not scale.",
    ]),
    ("PS-05: Shared Memory for Coding Agents", [
        "Two agents. One Geniffy space.",
        "Geniffy is the memory layer - the only channel",
        "between Agent A and Agent B in this demo.",
    ]),
    ("Agent A: try, fail, save", [
        "Task: fix safe_div so 7 / 2 returns 3.5",
        "Tries int(a / b) -> test fails (got 3)",
        "Saves one durable fact: what, failed, why",
    ]),
    ("Agent B: fresh process, recall", [
        "New OS process. No chat history.",
        "No shared variables.",
        "Asks Geniffy for a briefing before acting.",
        "Geniffy recalls Agent A's failure -> skip it.",
    ]),
    ("Agent B: continue, pass", [
        "Tries true division: a / b",
        "Test passes: 3.5",
        "Saves the handoff.",
        "Delete Geniffy -> Agent B repeats the dead end.",
    ]),
    ("Where Geniffy is used", [
        "geniffy_memory.py is the only Geniffy client:",
        "  POST /v1/memories   -> save a fact",
        "  POST /v1/briefing   -> short cue-specific memory",
        "  POST /v1/context    -> raw context",
        "  X-Geniffy-Space     -> project isolation",
    ]),
    ("Space = isolation", [
        "One project, one space.",
        "Fresh space per demo run -> no stale memories.",
        "Forget a run -> drop the space.",
        "The API key stays in a 0600 env file, never in git.",
    ]),
    ("Built with Geniffy (MCP)", [
        "Coding agent connected to the MCP server:",
        "  https://api.geniffy.com/mcp",
        "mcporter: 13 tools (search, remember, correct, forget)",
        "Proof in mcp_proof.txt / mcp_proof.png",
    ]),
    ("Repo & closing", [
        "github.com/Alfonova-Node/ps05-shared-memory",
        "",
        "Shared memory turns isolated sessions",
        "into one continuous project.",
        "",
        "Buildathon 2026 · Studio1 · PS-05",
    ]),
]


def render(index):
    title, lines = SLIDES[index]
    img = Image.new("RGB", (W, H), "#0b1020")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 58], fill="#111827")
    d.text((24, 17), "PS-05  ·  Shared Memory for Coding Agents", font=f_head, fill="#e5e7eb")
    d.text((W - 150, 17), "Geniffy", font=f_head, fill="#22d3ee")
    d.text((60, 120), title, font=f_title, fill="#22d3ee")
    d.line([60, 185, 260, 185], fill="#22d3ee", width=3)
    y = 230
    for line in lines:
        if not line:
            y += 20
            continue
        wrapped = textwrap.wrap(line, width=88) or [""]
        for part in wrapped:
            color = "#e5e7eb"
            if "->" in part or part.startswith("  "):
                color = "#facc15"
            if "PASS" in part or "passes" in part:
                color = "#4ade80"
            if "FAIL" in part or "fails" in part or "failed" in part:
                color = "#f87171"
            d.text((60, y), part, font=f_body, fill=color)
            y += 34
    d.text((60, H - 40), f"{index + 1}/{len(SLIDES)}  ·  github.com/Alfonova-Node/ps05-shared-memory", font=f_small, fill="#6b7280")
    return img


def main():
    audio = ROOT / "narration.ogg"
    duration = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(audio)]
    ).strip())
    segments = [p.strip() for p in (ROOT / "narration.txt").read_text().split("\n\n") if p.strip()]
    words = [len(s.split()) for s in segments]
    total_words = sum(words)
    # Map narration paragraphs onto the slide list (repeat the last slide if needed).
    durations = [duration * w / total_words for w in words]

    frames = []
    for i, seconds in enumerate(durations):
        slide = min(i, len(SLIDES) - 1)
        frames += [render(slide)] * max(1, int(seconds * FPS))

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        for i, frame in enumerate(frames):
            frame.save(tmp_path / f"f{i:05d}.png")
        silent = tmp_path / "silent.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-framerate", str(FPS), "-i", str(tmp_path / "f%05d.png"),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", str(silent),
        ], check=True)
        out = ROOT / "demo_3min.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(silent), "-i", str(audio),
            "-c:v", "copy", "-c:a", "aac", "-shortest", "-movflags", "+faststart", str(out),
        ], check=True)
    print(out, out.stat().st_size, "bytes", f"{duration:.1f}s")


if __name__ == "__main__":
    main()
