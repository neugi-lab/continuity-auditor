#!/usr/bin/env python3
"""60-second offline demo (no key, no API call).

Regenerates the synthetic squad archive, runs the auditor pipeline in
--mock mode, scores findings against ground truth, runs the visibility
bench, and prints a screenshot-ready summary. The mock detector is a
deterministic pipeline stand-in, NOT Savant; the live run swaps in one
Savant request over the same archive (auditor.py --live).
"""
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).parent
sys.path.insert(0, str(ROOT / "bench"))
import generate_dataset  # noqa: E402


def main():
    archive = ROOT / "examples" / "squad-archive"
    meta = generate_dataset.generate(archive)
    print(f"== Synthetic squad archive: {meta['archive_chars']:,} chars "
          f"(~{meta['approx_tokens']:,} tokens), "
          f"{len(meta['planted'])} planted findings, 5 files ==", flush=True)

    subprocess.run([sys.executable, str(ROOT / "auditor.py"),
                    str(archive), "--mock", "--out", "out"],
                   check=True)
    result = json.loads((ROOT / "out" / "findings.json").read_text())
    found_keys = set()
    for f in result["findings"]:
        for t in meta["planted"]:
            if t.get("key") and t["key"] in f["explanation"]:
                found_keys.add(t["key"])
    planted_kv = [t for t in meta["planted"] if "value_b" in t]
    print(f"\nMock pipeline score vs ground truth: "
          f"{len(found_keys)}/{len(planted_kv)} planted key conflicts "
          f"surfaced; dangling threads are free-text and need the live "
          f"model. Report: out/report.html")
    for f in result["findings"][:5]:
        print(f"  [{f['kind']}] {f['position_a']} vs {f['position_b']}: "
              f"{f['explanation']}")

    print("\n== Visibility bench (dry-run ceiling, no API call) ==", flush=True)
    subprocess.run([sys.executable, str(ROOT / "bench" / "bench.py")],
                   check=True)
    print("\nLive version: SUBQ_API_KEY=... python3 auditor.py "
          "examples/squad-archive --live")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
