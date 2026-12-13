#!/usr/bin/env python3
"""Render demo_output.txt into a short terminal-style MP4.

Requires Pillow and ffmpeg. This is a teaser, not the narrated 3-minute video;
record narration over it or record the real terminal for the final submission.
"""

import subprocess
import tempfile
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1280, 720, 2
ROOT = Path(__file__).resolve().parent
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_BOLD_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

font = ImageFont.truetype(FONT_PATH, 21)
font_bold = ImageFont.truetype(FONT_BOLD_PATH, 21)
font_small = ImageFont.truetype(FONT_PATH, 16)
font_title = ImageFont.truetype(FONT_BOLD_PATH, 34)

VISIBLE_LINES = 20


def color_for(line):
    if "FAIL" in line:
        return "#f87171"
    if "PASS" in line:
        return "#4ade80"
    if "memory]" in line or "briefing" in line:
        return "#facc15"
    if "saved to Geniffy" in line:
        return "#c084fc"
    if line.startswith("==="):
        return "#22d3ee"
    return "#e5e7eb"


def render(screen, footer):
    img = Image.new("RGB", (W, H), "#0b1020")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 58], fill="#111827")
    d.text((24, 17), "geniffy memory demo  ·  PS-05", font=font_bold, fill="#e5e7eb")
    y = 88
    for line in screen:
        d.text((24, y), line, font=font, fill=color_for(line))
        y += 28
    d.text((24, H - 36), footer, font=font_small, fill="#6b7280")
    return img


def title_card():
    img = Image.new("RGB", (W, H), "#0b1020")
    d = ImageDraw.Draw(img)
    d.text((60, 240), "PS-05: Shared Memory", font=font_title, fill="#22d3ee")
    d.text((60, 290), "for Coding Agents", font=font_title, fill="#22d3ee")
    d.text((60, 370), "Two agents. One Geniffy space. No repeated dead ends.", font=font, fill="#e5e7eb")
    d.text((60, 410), "Agent A fails -> saves it. Agent B starts fresh -> recalls -> continues.", font=font, fill="#9ca3af")
    return img


def end_card():
    img = Image.new("RGB", (W, H), "#0b1020")
    d = ImageDraw.Draw(img)
    d.text((60, 260), "Agent B continued from Agent A's memory.", font=font_title, fill="#4ade80")
    d.text((60, 330), "github.com/Alfonova-Node/ps05-shared-memory", font=font, fill="#e5e7eb")
    d.text((60, 370), "Built for Buildathon 2026 · Studio1 · PS-05", font=font, fill="#9ca3af")
    return img


def main():
    raw = (ROOT / "demo_output.txt").read_text().splitlines()
    wrapped = []
    for line in raw:
        if not line:
            wrapped.append("")
        else:
            wrapped.extend(textwrap.wrap(line, width=96) or [""])

    frames = []
    frames += [title_card()] * (4 * FPS)
    screen = []
    for line in wrapped:
        screen.append(line)
        screen = screen[-VISIBLE_LINES:]
        duration = 0.8
        if "FAIL" in line:
            duration = 1.8
        elif "PASS" in line:
            duration = 2.2
        elif "memory]" in line or "briefing" in line:
            duration = 1.8
        elif "saved to Geniffy" in line:
            duration = 1.6
        elif line.startswith("==="):
            duration = 1.4
        frames += [render(screen, "Geniffy space: ps05_video_run")] * max(1, int(duration * FPS))
    frames += [end_card()] * (5 * FPS)

    with tempfile.TemporaryDirectory() as tmp:
        for i, frame in enumerate(frames):
            frame.save(Path(tmp) / f"f{i:05d}.png")
        out = ROOT / "demo.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-framerate", str(FPS), "-i", str(Path(tmp) / "f%05d.png"),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                str(out),
            ],
            check=True,
        )
        print(out, out.stat().st_size, "bytes", f"{len(frames) / FPS:.1f}s")


if __name__ == "__main__":
    main()
