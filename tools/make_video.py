#!/usr/bin/env python3
"""Render demo.mp4 (1920x1080, ~78s) from real artefacts of this repo.

Terminal panels show verbatim output captured from `python3 demo.py`,
`python3 flagship/rescore.py` and `python3 bench/bench.py` on
2026-12-12; corpus lines are quoted from flagship/corpus. No live API
call is made. Requires Pillow + ffmpeg (video tooling only; the
auditor itself is stdlib-only).

Usage: python3 tools/make_video.py [output.mp4]
"""
import pathlib
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
BG = (17, 19, 16)
CREAM = (243, 238, 226)
MUTED = (154, 160, 143)
VOLT = (163, 255, 0)
PANEL = (26, 29, 23)
BORDER = (51, 56, 44)
AMBER = (232, 169, 75)

SANS_B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def base(scene_no, label):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 10], fill=VOLT)
    d.text((90, 52), "ONE-SHOT CONTINUITY AUDITOR", font=font(MONO_B, 30),
           fill=MUTED)
    d.text((W - 90, 52), f"{scene_no:02d} / 07", font=font(MONO, 30),
           fill=MUTED, anchor="ra")
    if label:
        d.text((W - 90, 96), label, font=font(MONO, 26), fill=AMBER,
               anchor="ra")
    return img, d


def caption(d, text):
    f = font(SANS_B, 44)
    words, lines, cur = text.split(), [], ""
    for w in words:
        if d.textlength(cur + " " + w, font=f) > W - 360 and cur:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    y = H - 70 - 56 * len(lines)
    d.rectangle([70, y - 26, W - 70, H - 44], fill=(0, 0, 0))
    for ln in lines:
        d.text((W // 2, y), ln, font=f, fill=CREAM, anchor="ma")
        y += 56


def terminal(d, x, y, w, title, lines, shown, size=31):
    lh = size + 13
    h = 64 + lh * len(lines) + 26
    d.rounded_rectangle([x, y, x + w, y + h], 14, fill=PANEL,
                        outline=BORDER, width=2)
    d.text((x + 30, y + 16), title, font=font(MONO_B, 27), fill=MUTED)
    d.line([x, y + 60, x + w, y + 60], fill=BORDER, width=2)
    for i, ln in enumerate(lines[:shown]):
        col = VOLT if ln.startswith("$") else CREAM
        d.text((x + 30, y + 76 + i * lh), ln, font=font(MONO, size),
               fill=col)
    return y + h


def scene1():
    img, d = base(1, "LIVE RUN · SYNTHETIC CORPUS · SINGLE RUN, TEMP 1")
    d.text((90, 210), "1,176,021", font=font(SANS_B, 215), fill=CREAM)
    d.text((96, 450), "tokens. One request.", font=font(SANS_B, 92),
           fill=CREAM)
    d.text((96, 575), "40/40 found", font=font(SANS_B, 92), fill=VOLT)
    d.text((760, 575), "·  0 false positives", font=font(SANS_B, 92),
           fill=CREAM)
    d.text((96, 715), "SubQ Savant reads the whole archive at once — "
           "no chunking, no embeddings, no RAG.",
           font=font(SANS, 40), fill=MUTED)
    caption(d, "1,176,021 tokens. One request. 40 of 40 hidden continuity "
               "findings found, zero false positives.")
    return [(img, 6.0)]


def scene2():
    frames = []
    for shown in (1, 2, 2):
        img, d = base(2, "REAL CORPUS LINES · FLAGSHIP ARCHIVE")
        d.text((90, 160), "The pair nobody knew to search for",
               font=font(SANS_B, 68), fill=CREAM)
        cards = [
            ("01-harbour-decisions.md:L80  ·  January",
             "- [2027-01-01] [ara] deploy_window = 02:00",
             "(agreed in review, current policy)"),
            ("13-lighthouse-watch.md:L80  ·  November",
             "- [2027-11-01] [fajar] deploy_window = 04:30",
             "(confirmed in the latest review, current policy)"),
        ]
        for i, (pos, line, tail) in enumerate(cards[:shown]):
            y = 290 + i * 215
            d.rounded_rectangle([90, y, W - 90, y + 180], 14, fill=PANEL,
                                outline=BORDER, width=2)
            d.text((130, y + 26), pos, font=font(MONO_B, 30), fill=AMBER)
            d.text((130, y + 78), line, font=font(MONO, 38), fill=CREAM)
            d.text((130, y + 128), tail, font=font(MONO, 30), fill=MUTED)
        if shown == 2:
            d.text((90, 735), "Opposite halves of a 24-file archive. "
                   "Both claim to be current policy.",
                   font=font(SANS, 40), fill=MUTED)
        caption(d, "Two sides of one conflict, in opposite halves of the "
                   "archive. Retrieval can't query for a pair nobody "
                   "knows exists.")
        frames.append((img, 3.4 if shown == 1 else 3.3))
    return frames


DEMO_LINES = [
    "$ python3 demo.py",
    "== Synthetic squad archive: 63,676 chars (~15,919 tokens),",
    "   15 planted findings, 5 files ==",
    "files=5 lines=733 corpus_chars=66975 approx_tokens=16743",
    "mode=offline mock detector (not a model)",
    "findings=14 quote_verified=14/14 usage={}",
    "wrote out/findings.json, report.md, report.html",
    "",
    "Mock pipeline score vs ground truth: 12/12 planted key",
    "conflicts surfaced; dangling threads need the live model.",
]


def scene3():
    frames = []
    for shown in (1, 4, 7, len(DEMO_LINES)):
        img, d = base(3, "OFFLINE DEMO · MOCK DETECTOR · NO API CALL")
        d.text((90, 150), "Try it in one command", font=font(SANS_B, 68),
               fill=CREAM)
        terminal(d, 90, 255, W - 180, "terminal — real output",
                 DEMO_LINES, shown, size=34)
        caption(d, "One command, offline, no key: the full pipeline. The "
                   "mock is a stand-in — live swaps in one Savant request.")
        frames.append((img, 3.0))
    return frames


def scene4():
    frames = []
    for step in (1, 2):
        img, d = base(4, "EVIDENCE GATE · LOCAL VERIFICATION")
        d.text((90, 150), "Every quote verified, or flagged",
               font=font(SANS_B, 68), fill=CREAM)
        d.rounded_rectangle([90, 255, W - 90, 545], 14, fill=PANEL,
                            outline=BORDER, width=2)
        d.text((130, 285), "contradiction · confidence 0.99 · VERIFIED",
               font=font(MONO_B, 32), fill=VOLT)
        d.text((130, 345), "A  01-harbour-decisions.md:L80",
               font=font(MONO, 34), fill=AMBER)
        d.text((130, 392), "   deploy_window = 02:00  (current policy)",
               font=font(MONO, 34), fill=CREAM)
        d.text((130, 445), "B  13-lighthouse-watch.md:L80",
               font=font(MONO, 34), fill=AMBER)
        d.text((130, 492), "   deploy_window = 04:30  (current policy)",
               font=font(MONO, 34), fill=CREAM)
        if step == 2:
            d.text((90, 585), "Citation tiers:  A 39   B 0   C 1",
                   font=font(SANS_B, 64), fill=CREAM)
            d.text((90, 675), "Citations exact at cited line: 74/75 — "
                   "the gate caught the one wrong agent name.",
                   font=font(SANS, 40), fill=MUTED)
        caption(d, "Every finding quotes both sides with exact positions. "
                   "Tier A 39, C 1 — the gate caught the one wrong name.")
        frames.append((img, 7.0))
    return frames


RESCORE_LINES = [
    "$ python3 flagship/rescore.py",
    '  "usage": { "prompt_tokens": 1176021,',
    '             "completion_tokens": 21991,',
    '             "total_tokens": 1198012 },',
    '  "duration_s": 318.6,',
    '  "score": { "planted": 40, "matched": 40,',
    '             "tiers": {"A": 39, "B": 0, "C": 1},',
    '             "kind_ok": 40, "false_positives": 0,',
    '             "missed": [] },',
    '  "citations_exact_line": "74/75"',
]


def scene5():
    frames = []
    for shown in (1, 5, len(RESCORE_LINES)):
        img, d = base(5, "RECORDED LIVE RUN · RE-SCORED OFFLINE")
        d.text((90, 150), "Re-score it yourself", font=font(SANS_B, 68),
               fill=CREAM)
        terminal(d, 90, 255, W - 180, "terminal — real output",
                 RESCORE_LINES, shown, size=36)
        caption(d, "Don't trust the slide — re-score the preserved "
                   "artefacts offline, in one command.")
        frames.append((img, 4.0))
    return frames


BENCH_LINES = [
    "$ python3 bench/bench.py",
    "corpus_chars=307,930  pairs=24  (200–45,000 chars apart)",
    "regime                    overall   far>=4k   vfar>=16k",
    "one_shot                    24/24     14/14        6/6",
    "chunk_2000                   3/24      0/14        0/6",
    "chunk_4000                   6/24      0/14        0/6",
    "chunk_8000                  10/24      2/14        0/6",
    "chunk_16000                 14/24      5/14        0/6",
    "chunk_16000_overlap25       16/24      6/14        0/6",
]


def scene6():
    frames = []
    for shown in (3, len(BENCH_LINES)):
        img, d = base(6, "DRY-RUN STRUCTURAL CEILING · NO API CALL")
        d.text((90, 150), "Chunking can't contain the pair",
               font=font(SANS_B, 68), fill=CREAM)
        terminal(d, 90, 255, W - 180, "terminal — real output",
                 BENCH_LINES, shown, size=36)
        caption(d, "Very-far pairs: 0 of 6 visible to every chunk size "
                   "tested. One window sees all 24.")
        frames.append((img, 6.0))
    return frames


def scene7():
    img, d = base(7, "SYNTHETIC CORPORA · HONEST LIMITS IN RESULTS.md")
    d.text((90, 150), "Scale, measured live", font=font(SANS_B, 68),
           fill=CREAM)
    rows = [("20,181 tokens", "15/15"), ("61,617 tokens · held-out prose",
             "10/10"), ("140,758 tokens", "30/30"),
            ("1,176,021 tokens", "40/40")]
    for i, (a, b) in enumerate(rows):
        y = 265 + i * 82
        col = VOLT if i == 3 else CREAM
        d.text((90, y), a, font=font(MONO, 44), fill=MUTED)
        d.text((1150, y), b, font=font(SANS_B, 52), fill=col)
    d.text((90, 615), "Degradation runs published too: 37/40 at 755k "
           "tokens, tier A 24 and 20.", font=font(SANS, 40), fill=MUTED)
    d.text((90, 680), "One-Shot Continuity Auditor",
           font=font(SANS_B, 58), fill=CREAM)
    d.text((90, 755), "#BuiltWithSavant  #contest",
           font=font(MONO_B, 40), fill=VOLT)
    caption(d, "Honest tiers, published misses, raw artefacts in the "
               "repo. Built with Savant.")
    return [(img, 12.0)]


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "demo.mp4")
    frames = (scene1() + scene2() + scene3() + scene4() + scene5()
              + scene6() + scene7())
    total = sum(dur for _, dur in frames)
    print(f"{len(frames)} keyframes, {total:.1f}s")
    with tempfile.TemporaryDirectory() as td:
        listing = []
        for i, (img, dur) in enumerate(frames):
            p = pathlib.Path(td) / f"f{i:03d}.png"
            img.save(p)
            listing += [f"file '{p}'", f"duration {dur}"]
        listing.append(f"file '{pathlib.Path(td) / f'f{len(frames)-1:03d}.png'}'")
        concat = pathlib.Path(td) / "list.txt"
        concat.write_text("\n".join(listing))
        subprocess.run([
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
            "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
            "-t", f"{total:.1f}", "-r", "30", "-c:v", "libx264",
            "-preset", "veryfast",
            "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k",
            "-movflags", "+faststart", str(out)], check=True)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
