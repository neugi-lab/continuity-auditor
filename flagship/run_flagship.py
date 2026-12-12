#!/usr/bin/env python3
"""Flagship live run: ONE SubQ Savant request over the whole corpus.

Streaming SSE (long reasoning), raw response persisted before parsing,
findings scored locally against ground truth with tier A/B/C:
  A = both quotes verbatim AND both cited positions exact
  B = both quotes verbatim in corpus, position citation off (repairable)
  C = anything else (quote not verbatim / partial)
Key is read from the SUBQ_API_KEY environment variable only
(get your own at console.subq.ai); it is never printed or stored.
Uses auditor_snapshot.py -- the exact prompt/validation code
that produced the preserved flagship artefacts in out/.
"""
import os
import json
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
import auditor_snapshot as auditor  # prompt as run for the flagship

API_URL = "https://api.subq.ai/v1/chat/completions"
MODEL = "subq-savant-latest"
MAX_TOKENS = 180000


def load_key():
    key = os.environ.get("SUBQ_API_KEY", "").strip()
    if not key:
        raise SystemExit("SUBQ_API_KEY not set (get your own key at "
                         "console.subq.ai; never commit it)")
    return key


def stream_request(prompt, key, temperature=1):
    payload = {"model": MODEL, "temperature": temperature,
               "max_tokens": MAX_TOKENS, "stream": True,
               "stream_options": {"include_usage": True},
               "messages": [{"role": "user", "content": prompt}]}
    req = urllib.request.Request(
        API_URL, data=json.dumps(payload).encode(), method="POST",
        headers={"Content-Type": "application/json",
                 "Authorization": f"Bearer {key}"})
    content_parts, usage, finish = [], {}, None
    started = time.monotonic()
    with urllib.request.urlopen(req, timeout=2400) as resp:
        for raw in resp:
            line = raw.decode("utf-8", errors="replace").strip()
            if not line.startswith("data:"):
                continue
            data = line[5:].strip()
            if data == "[DONE]":
                break
            try:
                chunk = json.loads(data)
            except json.JSONDecodeError:
                continue
            if chunk.get("usage"):
                usage = chunk["usage"]
            for choice in chunk.get("choices", []):
                delta = choice.get("delta") or {}
                if delta.get("content"):
                    content_parts.append(delta["content"])
                if choice.get("finish_reason"):
                    finish = choice["finish_reason"]
    return "".join(content_parts), usage, finish, round(
        time.monotonic() - started, 1)


def norm(s):
    return re.sub(r"\s+", " ", s or "").strip().lower()


def score(findings, truth, corpus):
    hay = norm(corpus)
    matched, details = {}, []
    for f in findings:
        text = norm(" ".join(str(f.get(k, "")) for k in
                             ("claim_a", "claim_b", "explanation")))
        hit = None
        for item in truth:
            if item["key"] in matched:
                continue
            if item["kind"] == "dangling-thread":
                words = [w for w in re.findall(r"[a-z]{5,}",
                                               item["value_a"].lower())
                         if w not in ("confirm", "whether", "question",
                                      "commitment", "follow")]
                if sum(w in text for w in words) >= 3:
                    hit = item
                    break
            elif (item["key"].lower() in text
                  and norm(item["value_a"]) in text
                  and norm(item["value_b"]) in text):
                hit = item
                break
        qa = norm(f.get("claim_a", "")) in hay if f.get("claim_a") else False
        qb = norm(f.get("claim_b", "")) in hay if f.get("claim_b") else False
        positions = {f.get("position_a"), f.get("position_b")} - {"", None}
        if hit:
            valid = {hit.get("position_a"), hit.get("position_b"),
                     hit.get("position_reliance")} - {None}
            pos_exact = bool(positions) and positions <= valid
            if hit["kind"] == "dangling-thread":
                quotes_ok = qa  # single-sided by nature
            else:
                quotes_ok = qa and qb
            tier = "A" if (quotes_ok and pos_exact) else (
                "B" if quotes_ok else "C")
            matched[hit["key"]] = {"tier": tier,
                                   "kind_ok": f.get("kind") == hit["kind"]}
            details.append({"key": hit["key"], "tier": tier,
                            "kind": f.get("kind"),
                            "kind_expected": hit["kind"]})
        else:
            details.append({"key": None, "tier": "FP",
                            "kind": f.get("kind"),
                            "claim_a": str(f.get("claim_a", ""))[:120]})
    tiers = {t: sum(1 for v in matched.values() if v["tier"] == t)
             for t in "ABC"}
    return {"planted": len(truth), "matched": len(matched),
            "tiers": tiers,
            "kind_ok": sum(1 for v in matched.values() if v["kind_ok"]),
            "false_positives": sum(1 for d in details
                                   if d["tier"] == "FP"),
            "missed": [t["key"] for t in truth
                       if t["key"] not in matched],
            "details": details}


def main():
    corpus_dir = HERE / "corpus"
    corpus, stats = auditor.ingest(corpus_dir)
    prompt = auditor.build_prompt(corpus)
    print(f"files={stats['files']} lines={stats['lines']} "
          f"corpus_chars={stats['corpus_chars']} "
          f"prompt_chars={len(prompt)}", flush=True)
    temperature = 1
    if "--temperature" in sys.argv:
        temperature = float(sys.argv[sys.argv.index("--temperature") + 1])
    if "--dry" in sys.argv:
        print("dry-run only, no API call")
        return
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    marker = out / "run-started.json"
    if marker.exists() and "--force" not in sys.argv:
        raise SystemExit("run marker exists; refusing duplicate live "
                         "request (use --force only after checking)")
    marker.write_text(json.dumps(
        {"started_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
         "model": MODEL, "max_tokens": MAX_TOKENS,
         "prompt_chars": len(prompt)}), encoding="utf-8")
    try:
        content, usage, finish, duration = stream_request(
            prompt, load_key(), temperature)
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")[:500]
        (out / "error.json").write_text(json.dumps(
            {"http": e.code, "body": body}), encoding="utf-8")
        raise SystemExit(f"SubQ API HTTP {e.code}: {body}")
    raw = {"model": MODEL, "usage": usage, "finish_reason": finish,
           "duration_s": duration, "content": content}
    (out / "raw-response.json").write_text(
        json.dumps(raw, indent=2), encoding="utf-8")
    print(f"usage={usage} finish={finish} duration_s={duration} "
          f"content_chars={len(content)}", flush=True)
    findings = auditor.validate_findings(
        auditor.parse_model_json(content), corpus)
    truth = json.loads((corpus_dir / "ground-truth.json")
                       .read_text())["findings"]
    result = score(findings, truth, corpus)
    (out / "findings.json").write_text(json.dumps(
        {"stats": stats, "usage": usage, "finish_reason": finish,
         "duration_s": duration, "score": result,
         "findings": findings}, indent=2), encoding="utf-8")
    print(json.dumps({k: result[k] for k in
                      ("planted", "matched", "tiers", "kind_ok",
                       "false_positives", "missed")}, indent=2))


if __name__ == "__main__":
    main()
