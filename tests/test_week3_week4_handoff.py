from collections import Counter
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import pickle
import unittest

from src.coursework_corpus import META_KEYS, build, canonical_source_bytes, digest, encode_pair, read_pair, sections, write_pair
from src.coursework_quality import (
    apply_review, assert_export_minimised, coverage, exact_duplicates, inventory,
    load_inputs, select_sample, validate,
)


ROOT = Path(__file__).resolve().parents[1]


class CourseworkHandoffTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records, cls.manifest, cls.canonical, cls.source_hashes = load_inputs(ROOT)

    def profile(self, records):
        return inventory(records, self.canonical, self.source_hashes)

    def test_both_paired_exports_and_plain_pickle_compatibility(self):
        data = ROOT / "data"
        for suffix in ("", "_clean"):
            jsonl_path, pkl_path = data / f"prepared_chunks{suffix}.jsonl", data / f"chunks{suffix}.pkl"
            records = read_pair(jsonl_path, pkl_path)
            self.assertEqual(records, self.records)
            with pkl_path.open("rb") as file:
                objects = pickle.load(file)  # The local, generated coursework object only.
            self.assertEqual([(r["text"], r["metadata"]) for r in records],
                             [(d.page_content, d.metadata) for d in objects])

    def test_pair_rejects_content_and_hash_mismatch(self):
        with TemporaryDirectory() as folder:
            a, b = Path(folder) / "a.jsonl", Path(folder) / "b.pkl"
            hashes = write_pair(self.records, a, b)
            a.write_bytes(a.read_bytes().replace(b"Camera 1", b"Camera X", 1))
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                read_pair(a, b, hashes)
            with self.assertRaisesRegex(ValueError, "differ"):
                read_pair(a, b)

    def test_required_schema_and_traceability(self):
        for row in self.records:
            meta = row["metadata"]
            self.assertEqual(set(row), {"chunk_id", "text", "metadata"})
            self.assertEqual(set(meta), META_KEYS)
            blob = (ROOT / meta["source"]).read_bytes()
            section, line = sections(blob)[meta["section"]]
            self.assertEqual(row["text"], section[meta["start_char"]:meta["end_char"]])
            self.assertEqual(line, meta["section_start_line"])
            self.assertEqual(digest(canonical_source_bytes(blob)), meta["source_sha256"])

    def test_duplicate_groups_keep_both_sources(self):
        left, right = deepcopy(self.records[0]), deepcopy(self.records[-1])
        left["text"], right["text"] = "Identical\ntext", "Identical text"
        result = exact_duplicates([right, left])
        self.assertEqual(len(result), 2)
        self.assertEqual(result["group_id"].nunique(), 1)
        self.assertEqual(set(result["source"]), {left["metadata"]["source"], right["metadata"]["source"]})
        self.assertEqual(set(result["member_count"]), {2})
        self.assertTrue(exact_duplicates(self.records).empty)

    def test_pandera_validation_reports_fixture_failures_and_denominators(self):
        fixtures = deepcopy(self.records[:3])
        fixtures[0]["text"] = " "
        fixtures[1]["text"] += "\x0b"
        del fixtures[2]["metadata"]["source_sha256"]
        result, failures = validate(self.profile(fixtures), input_kind="synthetic-unit-test")
        for rule in ("text_present", "no_invalid_char", "metadata_complete", "source_hash"):
            row = result.set_index("rule").loc[rule]
            self.assertEqual((row["failure_count"], row["failure_percent"]), (1, 33.33))
        self.assertEqual(set(failures["input_kind"]), {"synthetic-unit-test"})
        self.assertEqual(result.set_index("rule").loc["source_lineage", "failure_count"], 3)

    def test_review_handles_every_live_flag(self):
        _, failures = validate(self.profile(self.records))
        reviews = json.loads((ROOT / "docs/week4_review_decisions.json").read_text(encoding="utf-8"))
        self.assertEqual([row["chunk_id"] for row in select_sample(self.records)],
                         [row["chunk_id"] for row in reviews["manual_sample"]])
        clean, reviewed, drop = apply_review(self.records, failures, exact_duplicates(self.records), reviews["triage"])
        self.assertEqual(clean, self.records)
        self.assertEqual(drop, [])
        self.assertEqual(set(reviewed["review_decision"]), {"Retain"})
        with self.assertRaisesRegex(ValueError, "Flag and decision"):
            apply_review(self.records, failures, exact_duplicates(self.records), reviews["triage"][:-1])

    def test_unresolved_hard_fail_cannot_pass_review(self):
        records = deepcopy(self.records[:1])
        records[0]["text"] = ""
        _, failures = validate(self.profile(records))
        triage = [{"chunk_id": row.chunk_id, "rule": row.rule, "decision": "Retain",
                   "evidence": "synthetic test only", "reason": "test"} for row in failures.itertuples()]
        with self.assertRaisesRegex(ValueError, "Unresolved hard fail"):
            apply_review(records, failures, exact_duplicates(records), triage)

    def test_deterministic_export_and_count_reporting(self):
        first, sources, _ = build(ROOT)
        second, _, _ = build(ROOT)
        self.assertEqual(first, second)
        self.assertEqual(encode_pair(first), encode_pair(second))
        self.assertEqual(encode_pair(first), encode_pair(self.records))
        self.assertEqual(self.manifest["record_count"], len(first))
        self.assertEqual(self.manifest["source_counts"], Counter(row["metadata"]["source"] for row in first))
        self.assertEqual(coverage(first, "topic")["chunks"].sum(), len(first))
        self.assertEqual(len(sources), 4)

    def test_export_minimisation_and_sensitive_fixture_rejection(self):
        assert_export_minimised(self.records)
        fixture = deepcopy(self.records[:1])
        fixture[0]["text"] = "Subject ID: SYNTHETIC_TEST"
        with self.assertRaisesRegex(ValueError, "Possible personal"):
            assert_export_minimised(fixture)
        fixture[0]["metadata"]["biometric_embedding"] = []
        with self.assertRaisesRegex(ValueError, "Unexpected export fields"):
            assert_export_minimised(fixture)

    def test_source_checkout_line_endings_do_not_change_lineage(self):
        with TemporaryDirectory() as folder:
            alternate = Path(folder)
            (alternate / "docs").mkdir()
            for source in self.manifest["sources"]:
                path = source["source"]
                blob = canonical_source_bytes((ROOT / path).read_bytes())
                (alternate / path).write_bytes(blob.replace(b"\n", b"\r\n"))
            self.assertEqual(build(alternate), build(ROOT))


if __name__ == "__main__":
    unittest.main()
