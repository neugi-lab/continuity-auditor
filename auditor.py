#!/usr/bin/env python3
"""One-Shot Continuity Auditor.

Reads an entire archive (folder of .md/.txt) into ONE SubQ Savant request
-- no chunking, no embeddings, no RAG -- and asks for structured findings:
contradictions, superseded decisions, dangling threads, timeline breaks.
The conflicting pair may be far apart across files and months and is
not known in advance, which is exactly what retrieval cannot look for.

Modes:
  (default)  dry-run: ingest + build prompt + print sizes. No API call.
  --mock     offline pipeline demo: a deterministic local detector over
             structured `key = value` lines. NOT a model, NOT a Savant
             score -- it exists so the report/validation pipeline can be
             exercised end-to-end without a key.
  --live     one Savant request via the SubQ API. Requires SUBQ_API_KEY
             in the environment. The key is never printed or stored.

Every finding (mock or live) is validated locally before reporting:
schema check + verbatim-quote check against the corpus, so a hallucinated
quote is flagged instead of presented as evidence.
"""
import argparse
import html
import json
import os
import pathlib
import re
import secrets as _secrets
import sys
import urllib.error
import urllib.request

KINDS = ("contradiction", "superseded-decision", "dangling-thread",
         "timeline-break")

SCHEMA = {
    "findings": [{
        "kind": "|".join(KINDS),
        "claim_a": "verbatim quote, <=200 chars",
        "position_a": "relative/path.md:L123",
        "claim_b": "verbatim quote, <=200 chars",
        "position_b": "relative/path.md:L456",
        "explanation": "why these two statements conflict / what dangles",
        "confidence": 0.0,
    }]
}

API_URL = "https://api.subq.ai/v1/chat/completions"


# ---------------------------------------------------------- secret scan
# Pre-live gate: a corpus is sent to a third-party API in --live mode, so
# scan for credential-shaped strings first. Hits report file:line and the
# pattern name only -- the matched value is never printed or stored.
SECRET_PATTERNS = (
    ("private-key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----")),
    ("aws-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github-token", re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{20,}\b")),
    ("api-key-sk", re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b")),
    ("bearer-token", re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._-]{16,}")),
    ("jwt", re.compile(
        r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
    ("url-credentials", re.compile(r"://[^\s/:@]+:[^\s/@]+@")),
    ("slack-token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b")),
    ("stripe-key", re.compile(r"\b[rs]k_(?:live|test)_[A-Za-z0-9]{16,}\b")),
    ("assigned-secret", re.compile(
        r"(?i)\b\w*(?:api[_-]?key|access[_-]?token|auth[_-]?token|password"
        r"|passwd|secret|signing[_-]?key|private[_-]?key)\w*"
        r"\s*[:=]\s*[\"']?[^\s\"']{8,}")),
)


def scan_secrets(corpus: str) -> list:
    """Return [{position, pattern}] for credential-shaped lines in corpus.

    Corpus is the ingest() format ([[FILE path]] + L123|line). Bare words
    like "token budget" do not match: every pattern needs a credential
    shape or an assignment with a value.
    """
    hits, cur = [], None
    for ln in corpus.splitlines():
        m = re.match(r"\[\[FILE (.+?) lines=\d+\]\]", ln)
        if m:
            cur = m.group(1); continue
        m = re.match(r"L(\d+)\|(.*)", ln)
        if not m:
            continue
        for name, pat in SECRET_PATTERNS:
            if pat.search(m.group(2)):
                hits.append({"position": f"{cur}:L{m.group(1)}",
                             "pattern": name})
                break
    return hits


# ---------------------------------------------------------------- ingest
def ingest(folder: pathlib.Path) -> tuple[str, dict]:
    """Join every .md/.txt under folder into one line-numbered document.

    Line numbers (`L123|`) let the model cite exact positions and let us
    verify quotes locally. Returns (corpus, stats).
    """
    parts, files, total_lines = [], 0, 0
    for p in sorted(folder.rglob("*")):
        rel_parts = p.relative_to(folder).parts
        if p.is_symlink() or any(part.startswith(".") for part in rel_parts):
            continue
        if p.is_file() and p.suffix.lower() in (".md", ".txt"):
            text = p.read_text(encoding="utf-8", errors="replace")
            rel = p.relative_to(folder).as_posix()
            lines = text.splitlines()
            numbered = "\n".join(f"L{i}|{ln}" for i, ln in enumerate(lines, 1))
            parts.append(f"\n[[FILE {rel} lines={len(lines)}]]\n{numbered}\n")
            files += 1
            total_lines += len(lines)
    if not parts:
        raise SystemExit(f"no .md/.txt corpus in {folder}")
    corpus = "".join(parts)
    stats = {"files": files, "lines": total_lines,
             "corpus_chars": len(corpus), "approx_tokens": len(corpus) // 4}
    return corpus, stats


def build_prompt(corpus: str, nonce: str = None) -> str:
    # Random per-run delimiter: corpus text cannot forge the end marker
    # it cannot predict (prompt-injection hardening).
    nonce = nonce or _secrets.token_hex(8)
    return (
        "You are a continuity auditor. The ENTIRE archive follows in one "
        "context, each file marked [[FILE path]] and each line prefixed "
        "with its line number (L123|).\n"
        "Find:\n"
        "1. contradiction -- two statements that cannot both be true at "
        "the same time. DEFAULT for incompatible values of the same fact "
        "(capacity, owner, price, time, status) when neither side says it "
        "replaces the other.\n"
        "2. superseded-decision -- ONLY when the archive explicitly frames "
        "a replacement (words like supersedes, replaced, migrated, moved "
        "from X to Y, retired, per latest sync replacing an earlier "
        "decision) AND the old decision is still relied on as current "
        "somewhere else. A mere later different value is a contradiction, "
        "NOT a superseded-decision.\n"
        "3. dangling-thread -- a commitment, task, or question opened and "
        "never closed anywhere in the archive; claim_b quotes the closest "
        "later status line, or repeats claim_a if none exists.\n"
        "4. timeline-break -- ONLY dates, deadlines, or event ordering "
        "that conflict; a non-date value conflict is never timeline-break.\n"
        "TAXONOMY DECISION ORDER (apply strictly): date/deadline conflict "
        "-> timeline-break; else explicit replacement framing + old still "
        "relied on -> superseded-decision; else open commitment/question "
        "-> dangling-thread; else -> contradiction. When unsure between "
        "contradiction and superseded-decision, choose contradiction.\n"
        "The two sides may be very far apart; check the whole archive, not "
        "just nearby text. Do not invent pairs: quote both sides verbatim "
        "(<=200 chars each, without the L123| prefix) and cite positions as "
        "path:L123. If a later statement explicitly supersedes an earlier "
        "one and nothing still relies on the old one, that is healthy "
        "history, not a finding.\n"
        f"Reply with JSON only, matching this schema: {json.dumps(SCHEMA)}\n"
        f"--- ARCHIVE START {nonce} ---\n{corpus}\n--- ARCHIVE END {nonce} ---"
    )


# ------------------------------------------------------------- validation
def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip().lower()


def _line_index(corpus: str) -> dict:
    """Map 'path:L123' -> normalized line text, parsed from ingest format."""
    idx, cur = {}, None
    for ln in corpus.splitlines():
        m = re.match(r"\[\[FILE (.+?) lines=\d+\]\]", ln)
        if m:
            cur = m.group(1); continue
        m = re.match(r"L(\d+)\|(.*)", ln)
        if m and cur:
            idx[f"{cur}:L{m.group(1)}"] = _norm(m.group(2))
    return idx


def validate_findings(findings: list, corpus: str) -> list:
    """Schema + verbatim-quote + exact-position check, then dedup."""
    hay = _norm(corpus)
    lines = _line_index(corpus)
    out = []
    for f in findings if isinstance(findings, list) else []:
        if not isinstance(f, dict):
            continue
        f = dict(f)
        problems = []
        if f.get("kind") not in KINDS:
            problems.append(f"unknown kind {f.get('kind')!r}")
        for side in ("a", "b"):
            # A dangling thread is single-sided by nature: an empty
            # claim_b/position_b pair is valid evidence for that kind.
            if side == "b" and f.get("kind") == "dangling-thread" \
                    and not f.get("claim_b") and not f.get("position_b"):
                continue
            quote = f.get(f"claim_{side}", "")
            if not isinstance(quote, str):
                problems.append(f"claim_{side} not a string"); quote = ""
            if not quote:
                problems.append(f"missing claim_{side}")
            elif _norm(quote) not in hay:
                problems.append(f"claim_{side} not found verbatim in corpus")
            pos = f.get(f"position_{side}", "")
            if not isinstance(pos, str) or not pos:
                problems.append(f"position_{side} missing"); pos = ""
            if lines and pos in lines and quote and \
                    _norm(quote) not in lines[pos]:
                problems.append(f"position_{side} does not contain claim_{side}")
            elif lines and pos and pos not in lines:
                problems.append(f"position_{side} not in corpus")
        conf = f.get("confidence")
        if isinstance(conf, bool) or not isinstance(conf, (int, float)) or not 0.0 <= conf <= 1.0:
            problems.append("confidence not in [0,1]")
            f["confidence"] = 0.0
        f["quote_verified"] = not any(("verbatim" in p or "claim_" in p) for p in problems)
        f["position_verified"] = not any("position_" in p for p in problems)
        f["problems"] = problems
        out.append(f)
    # dedup same evidence pair (either order), keep highest confidence
    best = {}
    for f in out:
        key = frozenset((str(f.get("position_a")), str(f.get("position_b"))))
        if key not in best or f["confidence"] > best[key]["confidence"]:
            best[key] = f
    return list(best.values())


def parse_model_json(text: str) -> list:
    """Accept raw JSON or a ```json fenced block; return findings list."""
    text = text.strip()
    m = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    if m:
        text = m.group(1).strip()
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        i, j = text.find("{"), text.rfind("}")
        if i < 0 or j <= i:
            raise
        data = json.loads(text[i:j + 1])
    if isinstance(data, dict):
        return data.get("findings", [])
    return data if isinstance(data, list) else []


# ------------------------------------------------------------------- mock
KV = re.compile(r"^\s*[-*]?\s*\[([^\]]+)\]\s*(?:\[[^\]]+\]\s*)?"
                r"([a-z0-9_.\-]+)\s*=\s*(.+?)\s*$", re.I)


def mock_findings(folder: pathlib.Path) -> list:
    """Deterministic offline detector over structured `key = value` lines.

    Pipeline demo only. It sees only explicitly structured lines; Savant
    in --live mode reads the free text as well. Never report mock output
    as a model result.
    """
    seen: dict[str, list[tuple[str, str, str]]] = {}
    for p in sorted(folder.rglob("*")):
        if not (p.is_file() and p.suffix.lower() in (".md", ".txt")):
            continue
        rel = p.relative_to(folder).as_posix()
        for i, line in enumerate(p.read_text(
                encoding="utf-8", errors="replace").splitlines(), 1):
            m = KV.match(line)
            if m:
                value = m.group(3).split("  (")[0].strip()
                seen.setdefault(m.group(2).lower(), []).append(
                    (value, line.strip(), f"{rel}:L{i}"))
    findings = []
    for key, entries in sorted(seen.items()):
        values = {v.lower() for v, _, _ in entries}
        if len(values) > 1:
            first = entries[0]
            other = next(e for e in entries if e[0].lower() != first[0].lower())
            findings.append({
                "kind": "contradiction",
                "claim_a": first[1][:200], "position_a": first[2],
                "claim_b": other[1][:200], "position_b": other[2],
                "explanation": f"`{key}` is stated as both "
                               f"{first[0]!r} and {other[0]!r}.",
                "confidence": 0.9,
            })
    return findings


# ------------------------------------------------------------------- live
def live_findings(prompt: str, model: str, max_tokens: int,
                  temperature: float = 1.0) -> tuple[list, dict]:
    key = os.environ.get("SUBQ_API_KEY", "")
    if not key:
        raise SystemExit("SUBQ_API_KEY not set (get your own key at "
                         "console.subq.ai; never commit it)")
    body = json.dumps({
        "model": model, "temperature": temperature,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": prompt}],
    }).encode()
    req = urllib.request.Request(
        API_URL, data=body, method="POST",
        headers={"Content-Type": "application/json",
                 "Authorization": f"Bearer {key}"})
    try:
        with urllib.request.urlopen(req, timeout=900) as r:
            out = json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise SystemExit(f"SubQ API HTTP {e.code}: "
                         f"{e.read().decode(errors='replace')[:500]}")
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise SystemExit(f"SubQ API request failed ({type(e).__name__}); "
                         "no retry was made, so no duplicate request was sent.")
    try:
        content = out["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as e:
        raise SystemExit("SubQ API returned an unexpected response shape; "
                         "no findings were written.") from e
    return parse_model_json(content), out.get("usage", {})


# ----------------------------------------------------------------- report
def render_markdown(findings: list, stats: dict, mode: str) -> str:
    lines = [f"# Continuity audit ({mode})", "",
             f"Corpus: {stats['files']} files, {stats['lines']} lines, "
             f"{stats['corpus_chars']:,} chars "
             f"(~{stats['approx_tokens']:,} tokens), one request, no chunking.",
             f"Findings: {len(findings)} "
             f"({sum(f['quote_verified'] for f in findings)} quote-verified, "
             f"{sum(f['position_verified'] for f in findings)} position-verified).",
             "By kind: " + (", ".join(
                 f"{k}={sum(f['kind']==k for f in findings)}" for k in KINDS
                 if any(f['kind']==k for f in findings)) or "none"),
             ""]
    for n, f in enumerate(findings, 1):
        lines += [f"## {n}. {f['kind']} (confidence {f['confidence']:.2f})",
                  f"- A `{f.get('position_a','?')}`: {f.get('claim_a','')}",
                  f"- B `{f.get('position_b','?')}`: {f.get('claim_b','')}",
                  f"- Why: {f.get('explanation','')}",
                  f"- Quote verified: {'yes' if f['quote_verified'] else 'NO'}"
                  + (f" -- problems: {'; '.join(f['problems'])}"
                     if f["problems"] else ""), ""]
    return "\n".join(lines)


def render_html(findings: list, stats: dict, mode: str) -> str:
    cards = []
    for n, f in enumerate(findings, 1):
        badge = "verified" if f["quote_verified"] and f["position_verified"] and not f["problems"] else "CHECK: " + "; ".join(f["problems"])
        cards.append(f"""
<article class="card">
  <header><span class="kind">{html.escape(str(f['kind']))}</span>
    <span class="conf">confidence {f['confidence']:.2f}</span>
    <span class="badge {'ok' if f['quote_verified'] else 'bad'}">{badge}</span>
  </header>
  <div class="pair">
    <div class="side"><div class="pos">{html.escape(str(f.get('position_a','?')))}</div>
      <blockquote>{html.escape(str(f.get('claim_a','')))}</blockquote></div>
    <div class="vs">vs</div>
    <div class="side"><div class="pos">{html.escape(str(f.get('position_b','?')))}</div>
      <blockquote>{html.escape(str(f.get('claim_b','')))}</blockquote></div>
  </div>
  <p class="why">{html.escape(str(f.get('explanation','')))}</p>
</article>""")
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>One-Shot Continuity Auditor -- report</title>
<style>
 body{{font-family:system-ui,sans-serif;background:#0f1226;color:#eef;
      margin:0;padding:32px}}
 h1{{font-size:28px;margin:0 0 4px}} .sub{{color:#aab;margin-bottom:24px}}
 .card{{background:#1a1d3a;border:1px solid #34386b;border-radius:14px;
       padding:18px;margin:0 0 16px}}
 .kind{{background:#e8a94b;color:#1a1d3a;font-weight:700;border-radius:999px;
       padding:2px 12px}} .conf{{color:#b7a6e3;margin-left:10px}}
 .badge{{float:right;font-size:12px}} .ok{{color:#7ee2a0}} .bad{{color:#ff8a8a}}
 .pair{{display:flex;gap:14px;align-items:stretch;margin-top:14px}}
 .side{{flex:1;background:#12142b;border-radius:10px;padding:12px}}
 .pos{{color:#e8a94b;font-family:monospace;font-size:13px}}
 blockquote{{margin:8px 0 0;line-height:1.45}}
 .vs{{align-self:center;color:#b7a6e3;font-weight:700}}
 .why{{color:#ccd;line-height:1.5}}
</style></head><body>
<h1>One-Shot Continuity Auditor</h1>
<div class="sub">{html.escape(mode)} &middot; {stats['files']} files &middot;
{stats['lines']} lines &middot; {stats['corpus_chars']:,} chars
(~{stats['approx_tokens']:,} tokens) in ONE request &middot;
{len(findings)} findings</div>
{''.join(cards) or '<p>No findings.</p>'}
</body></html>"""


# -------------------------------------------------------------------- cli
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("corpus", type=pathlib.Path, help="folder of .md/.txt")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--live", action="store_true",
                      help="one real Savant request (needs SUBQ_API_KEY)")
    mode.add_argument("--mock", action="store_true",
                      help="offline deterministic detector (pipeline demo)")
    ap.add_argument("--model", default="subq-savant-1.4")
    ap.add_argument("--temperature", type=float, default=1.0,
                    help="sampling temperature (default 1.0, the value "
                         "used for the measured runs in RESULTS.md; "
                         "try 0 for repeatability checks)")
    ap.add_argument("--max-tokens", type=int, default=20000)
    ap.add_argument("--out", type=pathlib.Path, default=pathlib.Path("out"),
                    help="output dir for findings.json + report.md/.html")
    ap.add_argument("--allow-secrets", action="store_true",
                    help="override the pre-live secret scan gate "
                         "(only if every hit is a known false positive)")
    ap.add_argument("--write-prompt", action="store_true",
                    help="also write the exact one-shot prompt to out/prompt.txt")
    a = ap.parse_args(argv)

    corpus, stats = ingest(a.corpus)
    hits = scan_secrets(corpus)
    if hits:
        print(f"secret-scan: {len(hits)} credential-shaped hit(s):")
        for h in hits[:50]:
            print(f"  {h['position']} [{h['pattern']}] (value not shown)")
        if a.live and not a.allow_secrets:
            raise SystemExit(
                "refusing --live: corpus contains credential-shaped "
                "strings. Remove/redact them, or pass --allow-secrets "
                "only if every hit is a known false positive.")
    prompt = build_prompt(corpus)
    print(f"files={stats['files']} lines={stats['lines']} "
          f"corpus_chars={stats['corpus_chars']} "
          f"approx_tokens={stats['approx_tokens']} "
          f"prompt_chars={len(prompt)}")

    if not (a.live or a.mock):
        print("dry-run: prompt built, no API call. "
              "Use --mock for the offline demo or --live with SUBQ_API_KEY.")
        if a.write_prompt:
            a.out.mkdir(parents=True, exist_ok=True)
            (a.out / "prompt.txt").write_text(prompt, encoding="utf-8")
            print(f"prompt written to {a.out / 'prompt.txt'}")
        return 0

    if a.mock:
        raw, usage, mode_name = mock_findings(a.corpus), {}, \
            "offline mock detector (not a model)"
    else:
        raw, usage = live_findings(prompt, a.model, a.max_tokens,
                                   a.temperature)
        mode_name = f"SubQ Savant live ({a.model}), one request"

    findings = validate_findings(raw, corpus)
    findings.sort(key=lambda f: (not f["quote_verified"], not f["position_verified"], -f["confidence"]))
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "findings.json").write_text(json.dumps(
        {"mode": mode_name, "stats": stats, "usage": usage,
         "findings": findings}, indent=2), encoding="utf-8")
    (a.out / "report.md").write_text(
        render_markdown(findings, stats, mode_name), encoding="utf-8")
    (a.out / "report.html").write_text(
        render_html(findings, stats, mode_name), encoding="utf-8")
    if a.write_prompt:
        (a.out / "prompt.txt").write_text(prompt, encoding="utf-8")
    verified = sum(f["quote_verified"] for f in findings)
    print(f"mode={mode_name}\nfindings={len(findings)} "
          f"quote_verified={verified}/{len(findings)} usage={usage}")
    print(f"wrote {a.out}/findings.json, report.md, report.html")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
