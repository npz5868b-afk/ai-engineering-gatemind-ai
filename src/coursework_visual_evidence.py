"""Regenerate the coursework-safe aggregate from local research records.

Usage: python -m src.coursework_visual_evidence --fyp-root PATH
Only named reports and CSV manifests are opened. No image/video paths or subject IDs are emitted.
"""

from argparse import ArgumentParser
from collections import Counter
from itertools import combinations
from pathlib import Path
import csv
import json

from src.coursework_corpus import digest, write_json


def collect(fyp_root):
    sources = {}

    def load(evidence_id, relative):
        path = fyp_root / relative
        blob = path.read_bytes()
        sources[evidence_id] = {"path_relative_to_fyp_root": relative, "sha256": digest(blob)}
        return blob.decode("utf-8-sig")

    def report(evidence_id, relative, version):
        raw = json.loads(load(evidence_id, relative))
        sources[evidence_id]["version"] = version
        sources[evidence_id]["reported_run_date"] = raw.get("created_utc") or raw.get("date_utc")
        return raw

    def csv_rows(evidence_id, relative, version):
        rows = csv.DictReader(load(evidence_id, relative).splitlines())
        sources[evidence_id]["version"] = version
        return rows

    pad = "research/pad/"
    fr = "research/face_recognition/"
    raw = report("PAD-002E", pad + "dataset_audits/celebA_spoof_PAD-002E_audit.json", "PAD-002E")
    diagnosis = report("PAD-002E-DIAG", pad + "dataset_audits/celebA_spoof_PAD-002E_diagnosis.json", "PAD-002E diagnosis")
    manifest = report("PAD-002F", pad + "manifests/CelebA_Spoof_PAD-002F_manifest_summary.json", "PAD-002F")
    smoke = report("PAD-003A", pad + "dataset_audits/CelebA_Spoof_PAD-003A_smoke.json", "PAD-003A smoke")
    export = report("PAD-004", pad + "PAD004/pad004_export_report.json", "PAD-004 full frame")
    scan = report("PAD-005", pad + "PAD005/pad005_audit_report.json", "PAD-005 full scan")
    roi = report("PAD-006", pad + "PAD006/roi_metadata/pad006_roi_report.json", "PAD-006 corrected ROI report")
    preflight = report("PAD-007A", pad + "PAD007A/pad007a_preflight_local.json", "PAD-007A local preflight")
    evidence = report("PAD-007A-REVIEW", pad + "PAD008/pad007a_evidence_audit.json", "PAD-008 review of PAD-007A")
    exact_list = list(csv_rows("PAD-005-EXACT", pad + "PAD005/exact_cross_split_examples.csv", "PAD-005 saved exact pairs"))
    near_list = list(csv_rows("PAD-005-NEAR", pad + "PAD005/dhash_near_cross_split_examples.csv", "PAD-005 capped near candidates"))
    exact_validation = {row["val_path"] for row in exact_list}
    near_validation = {row["val_path"] for row in near_list}
    full = scan["full_audit"]
    assert len(exact_list) == len(exact_validation) == full["exact_jpeg_sha256_cross_split_val_matches"] == preflight["unique_exact_validation_samples"]
    assert len(near_list) == len(near_validation) == preflight["near_candidate_saved_examples"]
    assert len(near_validation & exact_validation) == preflight["near_saved_examples_overlapping_exact"]
    assert len(near_validation - exact_validation) == evidence["near_examples_remaining_clean"]
    assert sum(row["val_label"] != row["train_label"] for row in exact_list) == preflight["cross_split_exact_label_disagreements"]
    assert diagnosis["mismatch_count"] == raw["train"]["label_directory_mismatches"]
    assert preflight["matched_validation_count"] - len(exact_validation) == preflight["matched_clean_count"]
    assert not any([export["test_images_used"], roi["official_test_used"], preflight["official_test_used"], evidence["official_test_used"]])
    assert sum(export["counts"].values()) == full["images_scanned"]

    run = report("FR-002", fr + "manifests/digiface_p1_fr002_audit.json", "FR-002 / DigiFace-1M P1")
    load("FR-008B", fr + "hpc/FR_HPC001/FR008B_final_review.md")
    sources["FR-008B"]["version"] = "FR-008B final evidence review"
    ids, splits = {}, {}
    for split in ("train", "val", "test"):
        rows = csv_rows("FR-002-" + split.upper(), fr + f"manifests/digiface_p1_{split}.csv", "FR-002 P1 " + split)
        count_by_identity = Counter()
        for row in rows:
            if row["split"] != split:
                raise ValueError("Unexpected P1 split row")
            count_by_identity[row["identity_id"]] += 1
        ids[split] = set(count_by_identity)
        splits[split] = {
            "identities": len(count_by_identity), "images": sum(count_by_identity.values()),
            "images_per_identity_min": min(count_by_identity.values()),
            "images_per_identity_max": max(count_by_identity.values()),
        }
        assert splits[split]["images"] == run["image_split"][split]
        assert splits[split]["identities"] == run["id_split"][split]
    overlap = {a + "_" + b: len(ids[a] & ids[b]) for a, b in combinations(ids, 2)}
    assert all(count == run["id_overlap"] == 0 for count in overlap.values())

    return {
        "schema_version": 1,
        "scope": "Coursework-safe aggregate. Existing research coverage and manifest checks. No rerun of raw media or model inference.",
        "sources": sources,
        "celebA_spoof": {
            "official_metadata": {split: {key: raw[split][key] for key in (
                "entries", "live", "spoof", "bad_paths", "missing_images", "bad_labels", "label_directory_mismatches", "spoof_type_counts",
            )} for split in ("train", "test")},
            "original_shared_identity_folders": raw["shared_identity_count"],
            "working_protocol": manifest["counts"],
            "pad004_export_rows": export["counts"],
            "pad004_train_val_identity_folder_overlap": export["train_val_identity_folder_overlap"],
            "pad005_paths_and_decode": {key: full[key] for key in (
                "images_scanned", "unreadable_or_undecodable_jpeg_count", "missing_paths_count",
            )},
            "pad003a_decoded_smoke_cases": {split: len(rows) for split, rows in smoke["samples"].items()},
            "pad006_usable_roi": roi["roi_coverage"],
            "pad006_exclusions": roi["exclusions"],
            "pad006_edge_crossing_warnings": roi["warnings"]["box_crosses_image_edge"],
            "pad007a_matched_validation": preflight["matched_validation_count"],
            "pad007a_after_exact_exclusion": preflight["matched_clean_count"],
            "pad007a_clean_label_conflicts": preflight["folder_label_conflicts_clean"],
            "exported_jpeg_exact_validation_matches": len(exact_validation),
            "cross_split_exact_label_disagreements": preflight["cross_split_exact_label_disagreements"],
            "near_dhash_candidate_count_reported": full["dhash64_cross_split_val_matches_hamming_leq_3"],
            "near_dhash_hamming_max": full["near_threshold"],
            "near_candidate_examples_available": len(near_validation),
            "near_examples_after_exact_exclusion": len(near_validation - exact_validation),
            "independent_test": "N.V. PAD004/005/006/007A have no official test evaluation. No target-camera independent protocol verified.",
        },
        "digiface_p1": {
            "source_archive_sha256_from_fr002": run["source_sha256"],
            "totals": {"images": run["file_entries"], "identities": run["identity_count"]},
            "manifest_splits": splits, "synthetic_identity_overlap": overlap,
            "independent_test": "N.V. P1 has a synthetic test partition. FR-008B documents validation only. Independent consented resident evaluation was not verified.",
        },
        "meva": {
            "publisher": "https://mevadata.org/",
            "release_notes": "https://mevadata.org/resources/README-meva-kf1-data.html",
            "local_status": "N.V. No GateMind MEVA release inventory, label review or split manifest located in the inspected project and dataset roots.",
            "gate": "HOLD",
        },
    }


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--fyp-root", type=Path, required=True)
    args = parser.parse_args()
    write_json(Path("docs/week4_visual_evidence.json"), collect(args.fyp_root))
