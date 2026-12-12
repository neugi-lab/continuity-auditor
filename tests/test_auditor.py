"""Stdlib unittest suite: python3 -m unittest discover -s tests -v"""
import json
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "bench"))
import auditor  # noqa: E402
import bench  # noqa: E402
import generate_dataset  # noqa: E402


class TestIngestPrompt(unittest.TestCase):
    def test_ingest_line_numbers_and_stats(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d)
            (p / "a.md").write_text("one\ntwo\n")
            (p / "b.txt").write_text("three\n")
            (p / "skip.json").write_text("{}")
            corpus, stats = auditor.ingest(p)
            self.assertEqual(stats["files"], 2)
            self.assertIn("[[FILE a.md", corpus)
            self.assertIn("L2|two", corpus)
            self.assertNotIn("skip.json", corpus)

    def test_prompt_contains_whole_corpus_and_schema(self):
        prompt = auditor.build_prompt("ARCHIVE-BODY")
        self.assertIn("ARCHIVE-BODY", prompt)
        self.assertIn("contradiction", prompt)
        self.assertIn("JSON only", prompt)


class TestValidation(unittest.TestCase):
    CORPUS = "[[FILE a.md]]\nL1|gate opens at dawn\nL9|gate opens at dusk"

    def test_verbatim_quotes_verified(self):
        f = auditor.validate_findings([{
            "kind": "contradiction", "claim_a": "gate opens at dawn",
            "position_a": "a.md:L1", "claim_b": "gate opens at dusk",
            "position_b": "a.md:L9", "explanation": "x",
            "confidence": 0.8}], self.CORPUS)
        self.assertTrue(f[0]["quote_verified"])
        self.assertEqual(f[0]["problems"], [])

    def test_hallucinated_quote_flagged(self):
        f = auditor.validate_findings([{
            "kind": "contradiction", "claim_a": "gate opens at noon",
            "position_a": "a.md:L1", "claim_b": "gate opens at dusk",
            "position_b": "a.md:L9", "explanation": "x",
            "confidence": 0.8}], self.CORPUS)
        self.assertFalse(f[0]["quote_verified"])

    def test_bad_kind_and_confidence_flagged(self):
        f = auditor.validate_findings([{
            "kind": "vibes", "claim_a": "gate opens at dawn",
            "claim_b": "gate opens at dusk", "confidence": 7}], self.CORPUS)
        self.assertTrue(f[0]["problems"])
        self.assertEqual(f[0]["confidence"], 0.0)

    def test_parse_fenced_json(self):
        raw = '```json\n{"findings": [{"kind": "contradiction"}]}\n```'
        self.assertEqual(len(auditor.parse_model_json(raw)), 1)


class TestDatasetAndMock(unittest.TestCase):
    def test_dataset_deterministic_and_mock_scores(self):
        with tempfile.TemporaryDirectory() as d:
            meta = generate_dataset.generate(pathlib.Path(d))
            meta2 = generate_dataset.generate(pathlib.Path(d))
            self.assertEqual(meta["archive_chars"], meta2["archive_chars"])
            corpus, _ = auditor.ingest(pathlib.Path(d))
            findings = auditor.validate_findings(
                auditor.mock_findings(pathlib.Path(d)), corpus)
            planted = {t["key"] for t in meta["planted"] if "value_b" in t}
            found = {k for k in planted
                     if any(k in f["explanation"] for f in findings)}
            # mock sees every structured planted conflict...
            self.assertEqual(found, planted)
            # ...flags healthy supersessions too (known mock limitation,
            # the live prompt explicitly excludes them)
            healthy = {h["key"] for h in
                       meta["healthy_supersessions_not_findings"]}
            self.assertTrue(any(k in f["explanation"]
                                for k in healthy for f in findings))
            self.assertTrue(all(f["quote_verified"] for f in findings))


class TestBench(unittest.TestCase):
    def test_one_shot_ceiling_beats_chunked(self):
        corpus, truth = bench.build_corpus()
        self.assertEqual(len(bench.detect(corpus)), len(truth))
        for size in bench.CHUNK_SIZES:
            self.assertLess(len(bench.chunked(corpus, size)), len(truth))
            self.assertLess(len(bench.chunked(corpus, size, size // 4)),
                            len(truth))


class TestReport(unittest.TestCase):
    def test_html_escapes_and_renders(self):
        findings = auditor.validate_findings([{
            "kind": "contradiction", "claim_a": "<script>x</script>",
            "position_a": "a.md:L1", "claim_b": "gate opens at dusk",
            "position_b": "a.md:L9", "explanation": "x",
            "confidence": 0.5}],
            "gate opens at dusk <script>x</script>")
        stats = {"files": 1, "lines": 2, "corpus_chars": 10,
                 "approx_tokens": 2}
        page = auditor.render_html(findings, stats, "test")
        self.assertNotIn("<script>x</script>", page)
        self.assertIn("&lt;script&gt;", page)
        self.assertIn("contradiction", auditor.render_markdown(
            findings, stats, "test"))



class TestChampionUpgrades(unittest.TestCase):
    def test_taxonomy_decision_order_in_prompt(self):
        p = auditor.build_prompt("X")
        self.assertIn("TAXONOMY DECISION ORDER", p)
        self.assertIn("choose contradiction", p)
    def test_position_mismatch_flagged(self):
        corpus = "[[FILE a.md lines=2]]\nL1|gate opens at dawn\nL2|gate opens at dusk"
        f = auditor.validate_findings([{"kind":"contradiction","claim_a":"gate opens at dawn","position_a":"a.md:L2","claim_b":"gate opens at dusk","position_b":"a.md:L2","explanation":"x","confidence":0.9}], corpus)
        self.assertFalse(f[0]["position_verified"])
    def test_dedup_same_pair(self):
        corpus = "[[FILE a.md lines=2]]\nL1|gate opens at dawn\nL2|gate opens at dusk"
        base = {"kind":"contradiction","claim_a":"gate opens at dawn","position_a":"a.md:L1","claim_b":"gate opens at dusk","position_b":"a.md:L2","explanation":"x","confidence":0.5}
        f = auditor.validate_findings([base, dict(base, confidence=0.9)], corpus)
        self.assertEqual(len(f), 1); self.assertEqual(f[0]["confidence"], 0.9)
    def test_parse_json_with_prose(self):
        self.assertEqual(len(auditor.parse_model_json('Here: {"findings":[{"kind":"contradiction"}]} done')), 1)
    def test_bool_confidence_rejected(self):
        corpus="[[FILE a.md lines=1]]\nL1|x"
        f=auditor.validate_findings([{"kind":"contradiction","claim_a":"x","position_a":"a.md:L1","claim_b":"x","position_b":"a.md:L1","confidence":True}],corpus)
        self.assertEqual(f[0]["confidence"],0.0)
    def test_dangling_single_sided_verified(self):
        corpus = "[[FILE a.md lines=1]]\nL1|TODO: confirm the lanterns"
        f = auditor.validate_findings([{"kind":"dangling-thread","claim_a":"TODO: confirm the lanterns","position_a":"a.md:L1","claim_b":"","position_b":"","explanation":"never closed","confidence":0.9}], corpus)
        self.assertTrue(f[0]["quote_verified"])
        self.assertTrue(f[0]["position_verified"])
        self.assertEqual(f[0]["problems"], [])
    def test_contradiction_missing_side_still_flagged(self):
        corpus = "[[FILE a.md lines=1]]\nL1|gate opens at dawn"
        f = auditor.validate_findings([{"kind":"contradiction","claim_a":"gate opens at dawn","position_a":"a.md:L1","claim_b":"","position_b":"","explanation":"x","confidence":0.9}], corpus)
        self.assertFalse(f[0]["quote_verified"])
    def test_empty_findings_report(self):
        stats={"files":1,"lines":1,"corpus_chars":1,"approx_tokens":0}
        self.assertIn("By kind: none", auditor.render_markdown([],stats,"test"))

class SecretScan(unittest.TestCase):
    def corpus(self, lines):
        body = "\n".join(f"L{i}|{ln}" for i, ln in enumerate(lines, 1))
        return f"\n[[FILE a.md lines={len(lines)}]]\n{body}\n"

    def test_dirty_hits_no_values(self):
        c = self.corpus([
            "key is AKIA" + "A" * 16,
            "token ghp_" + "x" * 24,
            "api_key = hunter2hunter2",
            "Authorization: Bearer " + "y" * 20,
        ])
        hits = auditor.scan_secrets(c)
        self.assertEqual(len(hits), 4)
        self.assertEqual([h["position"] for h in hits],
                         ["a.md:L1", "a.md:L2", "a.md:L3", "a.md:L4"])
        self.assertNotIn("hunter2", str(hits))

    def test_more_credential_shapes(self):
        c = self.corpus([
            "auth eyJ" + "a" * 12 + "." + "b" * 12 + "." + "c" * 12,
            "db postgres://user:FakePass123@host/db",
            "aws_secret_access_key = " + "w" * 20,
            "slack xoxb-" + "1" * 12 + "-" + "A" * 12,
            "google AIza" + "A" * 35,
            "signing_key = " + "ab" * 32,
            "stripe sk_live_" + "x" * 24,
        ])
        hits = auditor.scan_secrets(c)
        self.assertEqual(len(hits), 7)
        self.assertNotIn("FakePass123", str(hits))

    def test_clean_no_fp(self):
        c = self.corpus(["token budget is 1000", "the secret sauce recipe",
                         "password policy reviewed", "sk- short"])
        self.assertEqual(auditor.scan_secrets(c), [])

    def test_nonce_delimiter_unpredictable(self):
        p1, p2 = auditor.build_prompt("X"), auditor.build_prompt("X")
        self.assertNotEqual(p1, p2)
        self.assertIn("ARCHIVE START ", p1)


if __name__ == "__main__":
    unittest.main()
