"""Profile, validate and review the versioned GateMind coursework corpus."""

from collections import Counter, defaultdict
from pathlib import PurePosixPath
import json
import re

import pandas as pd
import pandera.pandas as pa
from pandera.errors import SchemaErrors

from src.coursework_corpus import CHUNK_ID, META_KEYS, SHA256, build, digest, file_hash, read_pair, write_pair


RULES = {
    "text_present": ("Hard fail", "Nonempty string after stripping", "An empty chunk has no usable evidence", "Quarantine"),
    "no_invalid_char": ("Hard fail", "No replacement or disallowed control characters", "Corruption can change source meaning", "Quarantine"),
    "metadata_complete": ("Hard fail", "Exact required keys and values of expected types", "Missing or extra fields break traceability or expose unrelated data", "Quarantine"),
    "source_version": ("Hard fail", "Allowlisted repository-relative source and nonempty version", "A reviewer must be able to identify the source snapshot", "Quarantine"),
    "valid_id": ("Hard fail", "Stable GM ID with 20 hexadecimal characters and matching metadata ID", "IDs are used in review and lineage joins", "Quarantine"),
    "unique_id": ("Hard fail", "ID occurs once in the input", "Repeated IDs make disposition and lineage ambiguous", "Quarantine"),
    "source_hash": ("Hard fail", "Lowercase SHA-256 of the actual source snapshot", "Hash drift can invalidate evidence", "Quarantine"),
    "source_lineage": ("Hard fail", "ID, text and metadata match the regenerated allowlisted source span", "A hash alone cannot show that the text came from the claimed section", "Quarantine"),
    "short_or_noisy": ("Warning", "At least 80 characters, no run of four spaces or newlines, and at least one word", "An 80-character screen catches brief headings and table artefacts for inspection. It is not a validity or semantic threshold.", "Further Review"),
    "current_context": ("Warning", "Current scope marker", "Historical engineering context needs an explicit reuse boundary", "Further Review"),
}

REVIEW_DECISIONS = {"Retain", "Correct", "Remove", "Quarantine", "Further Review"}
FAILURE_COLUMNS = [
    "evidence_id", "input_kind", "row", "chunk_id", "source", "section", "rule", "severity",
    "condition", "why", "failure_count", "failure_percent", "default_action", "review_decision",
]
DUPLICATE_COLUMNS = [
    "group_id", "text_sha256", "canonical_chunk_id", "chunk_id", "source", "section",
    "source_version", "source_sha256", "member_count", "decision", "reason",
]
BAD_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\ufffd]")
SENSITIVE = re.compile(
    r"(?i)(?:[A-Z]:[\\/]|[\w.+-]+@[\w.-]+\.[a-z]{2,}|\b\d{6}-\d{2}-\d{4}\b|"
    r"\b(?:pin|password|api[_ -]?key|subject[_ -]?id|embedding)\s*[:=]\s*[\w\[\"']+|"
    r"\b[^\s]+\.(?:jpe?g|png|mp4|avi|pt|ckpt|npy)\b)"
)


def exact_text_hash(text):
    normalized = re.sub(r"\s+", " ", text.strip())
    return digest(normalized.encode("utf-8"))


def assert_export_minimised(records):
    # Combined with the section allowlist and a manual source review. This is a pattern screen.
    for row in records:
        if set(row) != {"chunk_id", "text", "metadata"} or set(row["metadata"]) != META_KEYS:
            raise ValueError("Unexpected export fields")
        if SENSITIVE.search(json.dumps(row, ensure_ascii=False)):
            raise ValueError(f"Possible personal, media, secret or local path reference in {row['chunk_id']}")


def inventory(records, canonical, source_hashes):
    ids = Counter(row.get("chunk_id") for row in records)
    text_hashes = Counter(
        exact_text_hash(row["text"]) for row in records if isinstance(row.get("text"), str) and row["text"].strip()
    )
    rows = []
    for row in records:
        chunk_id, content, metadata = row.get("chunk_id"), row.get("text"), row.get("metadata")
        has_metadata = isinstance(metadata, dict)
        meta = metadata if has_metadata else {}
        text = content.strip() if isinstance(content, str) else ""
        source, version, sha = (meta.get(key) for key in ("source", "source_version", "source_sha256"))
        valid_path = isinstance(source, str) and source in source_hashes and not PurePosixPath(source).is_absolute()
        type_ok = all(
            type(meta.get(key)) is (int if key in {"section_start_line", "start_char", "end_char"} else str)
            and (bool(meta[key].strip()) if isinstance(meta[key], str) else meta[key] >= 0)
            for key in META_KEYS
        )
        rows.append({
            "chunk_id": chunk_id, "source": source or "", "section": meta.get("section", ""),
            "topic": meta.get("topic", ""), "scope": meta.get("scope", ""), "chars": len(text),
            "words": len(re.findall(r"\b\w+\b", text)), "source_ver": version or "",
            "metadata_missing": sorted(META_KEYS.difference(meta)),
            "duplicate_text": bool(text) and text_hashes[exact_text_hash(text)] > 1,
            "text_present": bool(text),
            "no_invalid_char": not bool(BAD_CHARS.search(content if isinstance(content, str) else "")),
            "metadata_complete": has_metadata and set(meta) == META_KEYS and type_ok,
            "source_version": valid_path and isinstance(version, str) and bool(version.strip()),
            "valid_id": isinstance(chunk_id, str) and bool(CHUNK_ID.fullmatch(chunk_id)) and meta.get("chunk_id") == chunk_id,
            "unique_id": ids[chunk_id] == 1,
            "source_hash": valid_path and isinstance(sha, str) and bool(SHA256.fullmatch(sha)) and source_hashes[source] == sha,
            "source_lineage": canonical.get(chunk_id) == row,
            "short_or_noisy": len(text) >= 80 and bool(re.search(r"\w", text)) and not re.search(r" {4,}|\n{4,}", text),
            "current_context": meta.get("scope") == "current",
        })
    return pd.DataFrame(rows)


def validate(profile, input_kind="real"):
    if profile.empty:
        raise ValueError("An empty corpus cannot be validated as acceptable")
    schema = pa.DataFrameSchema({
        name: pa.Column(bool, pa.Check.eq(True), nullable=False) for name in RULES
    })
    failing_rows = defaultdict(list)
    try:
        schema.validate(profile, lazy=True)
    except SchemaErrors as exc:
        for item in exc.failure_cases.itertuples(index=False):
            if item.column not in RULES or pd.isna(item.index) or item.column not in profile:
                raise
            failing_rows[item.column].append(int(item.index))
    summary, failures = [], []
    for rule, (severity, condition, why, action) in RULES.items():
        indexes = sorted(set(failing_rows[rule]))
        identifiers = []
        percent = round(100 * len(indexes) / len(profile), 2)
        for index in indexes:
            row = profile.loc[index]
            evidence_id = f"{input_kind}-{rule}-{index + 1:03d}"
            identifiers.append(evidence_id)
            failures.append(dict(zip(FAILURE_COLUMNS, (
                evidence_id, input_kind, index + 1, row.chunk_id, row.source, row.section, rule, severity,
                condition, why, len(indexes), percent, action, "",
            ), strict=True)))
        summary.append({
            "rule": rule, "severity": severity, "condition": condition, "why": why,
            "failure_count": len(indexes), "failure_percent": percent, "default_action": action,
            "evidence_ids": identifiers,
        })
    return pd.DataFrame(summary), pd.DataFrame(failures, columns=FAILURE_COLUMNS)


def exact_duplicates(records):
    groups = defaultdict(list)
    for row in records:
        if isinstance(row["text"], str) and row["text"].strip():
            groups[exact_text_hash(row["text"])].append(row)
    rows = []
    for text_sha, members in sorted(groups.items()):
        if len(members) < 2:
            continue
        members = sorted(members, key=lambda row: row["chunk_id"])
        for row in members:
            meta = row["metadata"]
            rows.append(dict(zip(DUPLICATE_COLUMNS, (
                "DUP-" + text_sha[:16], text_sha, members[0]["chunk_id"], row["chunk_id"],
                meta.get("source"), meta.get("section"), meta.get("source_version"), meta.get("source_sha256"),
                len(members), "Further Review", "Verify independent provenance or approve a documented exclusion",
            ), strict=True)))
    return pd.DataFrame(rows, columns=DUPLICATE_COLUMNS)


def select_sample(records, size=10):
    # Rank by a fixed salt and ID for the same result across runtimes and input order.
    return sorted(records, key=lambda row: digest(("week4-inspect-v1:" + row["chunk_id"]).encode()))[:size]


def coverage(records, key):
    rows = sorted(Counter(r["metadata"][key] for r in records).items(), key=lambda item: (-item[1], item[0]))
    return pd.DataFrame(
        [(label, count, round(count / len(records) * 100, 2)) for label, count in rows],
        columns=[key, "chunks", "percent"],
    )


def load_inputs(root):
    data = root / "data"
    manifest = json.loads((data / "week3_corpus_manifest.json").read_text(encoding="utf-8"))
    records = read_pair(data / "prepared_chunks.jsonl", data / "chunks.pkl", manifest["output_sha256"])
    if len(records) != manifest["record_count"]:
        raise ValueError("Input manifest count differs from the paired exports")
    built, sources, _ = build(root)
    if sources != manifest["sources"]:
        raise ValueError("The allowlisted source snapshots differ from the input manifest")
    expected = {row["chunk_id"]: row for row in built}
    if missing_ids := expected.keys() - {row["chunk_id"] for row in records}:
        raise ValueError(f"Approved source spans absent from the input pair: {sorted(missing_ids)}")
    source_hashes = {row["source"]: row["source_sha256"] for row in sources}
    return records, manifest, expected, source_hashes


def apply_review(records, failures, duplicates, reviews):
    decisions = {(r["chunk_id"], r["rule"]): r for r in reviews}
    if len(decisions) != len(reviews):
        raise ValueError("Duplicate case decisions")
    current_flags = set(zip(failures["chunk_id"], failures["rule"], strict=True))
    if set(decisions) != current_flags:
        raise ValueError("Flag and decision IDs differ. Update the review ledger before exporting.")
    if any(r["decision"] not in REVIEW_DECISIONS or not r["evidence"] or not r["reason"] for r in reviews):
        raise ValueError("Every triggered case requires a supported decision and an evidence reference")
    if not duplicates.empty:
        raise ValueError("Exact duplicate groups need a provenance review before clean export")
    drop = set()
    for row in failures.itertuples(index=False):
        action = decisions[(row.chunk_id, row.rule)]["decision"]
        if row.severity == "Hard fail" and action not in {"Remove", "Quarantine"}:
            raise ValueError(f"Unresolved hard fail: {row.chunk_id} / {row.rule}")
        if action == "Correct":
            raise ValueError("Correct an approved source and regenerate its lineage before clean export")
        if action == "Further Review":
            raise ValueError(f"Pending decision: {row.chunk_id} / {row.rule}")
        if action in {"Remove", "Quarantine"}:
            drop.add(row.chunk_id)
    clean = [row for row in records if row["chunk_id"] not in drop]
    assert_export_minimised(clean)
    verified = failures.copy()
    verified["review_decision"] = [
        decisions[(row.chunk_id, row.rule)]["decision"] for row in failures.itertuples(index=False)
    ]
    return clean, verified, sorted(drop)


def export_clean(root, clean):
    return write_pair(clean, root / "data/prepared_chunks_clean.jsonl", root / "data/chunks_clean.pkl")


def artifact_hashes(root, paths):
    return {path: file_hash(root / path) for path in paths}
