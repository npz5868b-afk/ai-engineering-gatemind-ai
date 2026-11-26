"""Build and verify the supplementary coursework text corpus."""

from collections import Counter
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
import json
import pickle
import re


BASE_COMMIT = "bdaf993"
SIZE = 500
METHOD = "markdown-section/paragraph-pack-500-v1"
ACCESS = "Project-authored coursework text for local review. No separate public reuse licence verified."
SOURCES = {
    "docs/GATEMIND_SCOPE_CURRENT.md": {
        "scope": "current",
        "sections": {
            "Secure facial authentication": "Face/PAD design",
            "Entrance activity intelligence": "Activity design",
            "System boundaries": "System boundaries",
            "Data governance and review": "Data governance",
            "Current requirement crosswalk": "Requirements traceability",
        },
    },
    "docs/week2_requirements.md": {
        "scope": "historical",
        "sections": {"Proposed Test Protocol and Boundary Conditions": "Evaluation protocol"},
    },
    "docs/week2_architecture_decisions.md": {
        "scope": "historical",
        "sections": {"Review of the V1 design": "Historical architecture"},
    },
    "docs/week3_pipeline_decisions.md": {
        "scope": "historical",
        "sections": {
            "Failure points and controls": "Preparation and lineage",
            "Preparation and Colab execution verification": "Preparation and lineage",
        },
    },
}
META_KEYS = {
    "chunk_id", "source", "source_sha256", "source_version", "section", "section_start_line",
    "start_char", "end_char", "topic", "scope", "transformation", "access_status", "owner",
}
CHUNK_ID = re.compile(r"GM-[0-9a-f]{20}\Z")
SHA256 = re.compile(r"[0-9a-f]{64}\Z")


def digest(blob):
    return sha256(blob).hexdigest()


def file_hash(path):
    return digest(path.read_bytes())


def canonical_source_bytes(blob):
    """Use repository LF line endings for the source hash on every platform."""
    return blob.replace(b"\r\n", b"\n").replace(b"\r", b"\n")


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")


def write_json(path, value):
    path.write_bytes(json_bytes(value))


def sections(blob):
    text = canonical_source_bytes(blob).decode("utf-8-sig")
    headings = list(re.finditer(r"^## ([^\n]+)\n", text, flags=re.M))
    result = {}
    for i, heading in enumerate(headings):
        end = headings[i + 1].start() if i + 1 < len(headings) else len(text)
        title = heading.group(1).strip()
        if title in result:
            raise ValueError(f"Ambiguous section heading: {title}")
        result[title] = (text[heading.end():end].strip(), text.count("\n", 0, heading.start()) + 1)
    return result


def fixed_spans(text):
    return [(i, min(i + SIZE, len(text))) for i in range(0, len(text), SIZE)]


def paragraph_spans(text):
    spans = []
    starts = [0] + [match.end() for match in re.finditer(r"\n[ \t]*\n+", text)]
    ends = [match.start() for match in re.finditer(r"\n[ \t]*\n+", text)] + [len(text)]
    for start, end in zip(starts, ends, strict=True):
        while end - start > SIZE:
            cut = text.rfind("\n", start + 1, start + SIZE + 1)
            if cut <= start:
                cut = text.rfind(" ", start + 1, start + SIZE + 1)
            if cut <= start:
                raise ValueError("An unbroken source token exceeds the chunk budget")
            spans.append((start, cut))
            start = cut + 1
        if spans and end - spans[-1][0] <= SIZE and text[spans[-1][1]:start].isspace():
            spans[-1] = (spans[-1][0], end)
        elif end > start:
            spans.append((start, end))
    return spans


def comparison(text, spans):
    internal = [end for _, end in spans if end < len(text)]
    return {
        "chunks": len(spans),
        "mid_word_cuts": sum(text[i - 1].isalnum() and text[i].isalnum() for i in internal),
        "cuts_within_paragraphs": sum(
            not re.match(r"\n[ \t]*\n", text[i:]) for i in internal
        ),
    }


def build(root):
    records, source_rows, comparisons = [], [], []
    for source, config in SOURCES.items():
        path = root / source
        if not path.is_file():
            raise FileNotFoundError(f"BLOCKED: approved coursework source missing: {source}")
        blob = path.read_bytes()
        source_sha = digest(canonical_source_bytes(blob))
        version = f"git:{BASE_COMMIT}" if config["scope"] == "historical" else "coursework-scope-freeze-v1"
        source_rows.append({
            "source": source, "source_sha256": source_sha, "source_version": version,
            "owner": "GateMind coursework author", "access_status": ACCESS,
            "sections": list(config["sections"]),
        })
        parsed = sections(blob)
        for title, topic in config["sections"].items():
            if title not in parsed or not parsed[title][0]:
                raise ValueError(f"BLOCKED: missing text for {source} / {title}")
            text, line = parsed[title]
            selected = paragraph_spans(text)
            # Packing may omit boundary whitespace only. Require every other character exactly once.
            cursor = 0
            for start, end in selected:
                if start < cursor or text[cursor:start].strip():
                    raise ValueError(f"Text omitted or overlapped in {source} / {title}")
                cursor = end
            if text[cursor:].strip():
                raise ValueError(f"Trailing text omitted in {source} / {title}")
            comparisons.append({
                "source": source, "section": title,
                "fixed": comparison(text, fixed_spans(text)),
                "paragraph_aware": comparison(text, selected),
            })
            for start, end in selected:
                identity = "\n".join((source, source_sha, title, str(start), str(end)))
                chunk_id = "GM-" + digest(identity.encode("utf-8"))[:20]
                metadata = {
                    "chunk_id": chunk_id, "source": source, "source_sha256": source_sha,
                    "source_version": version, "section": title, "section_start_line": line,
                    "start_char": start, "end_char": end, "topic": topic, "scope": config["scope"],
                    "transformation": METHOD, "access_status": ACCESS, "owner": "GateMind coursework author",
                }
                records.append({"chunk_id": chunk_id, "text": text[start:end], "metadata": metadata})
    assert records and len({row["chunk_id"] for row in records}) == len(records)
    return records, source_rows, comparisons


def encode_pair(records):
    jsonl = "".join(
        json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
        for row in records
    ).encode("utf-8")
    # A standard-library type keeps plain pickle.load compatible with the lab examples.
    # Decode the canonical representation so caller-specific object sharing cannot change pickle bytes.
    documents = [
        SimpleNamespace(page_content=row["text"], metadata=row["metadata"])
        for row in map(json.loads, jsonl.split(b"\n")[:-1])
    ]
    return jsonl, pickle.dumps(documents, protocol=4)


class CourseworkUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        if (module, name) == ("types", "SimpleNamespace"):
            return SimpleNamespace
        raise pickle.UnpicklingError(f"Unexpected pickle type: {module}.{name}")

    def persistent_load(self, pid):
        raise pickle.UnpicklingError("Persistent pickle references are unsupported")


def read_pair(jsonl_path, pickle_path, expected_hashes=None):
    jsonl, serialized = jsonl_path.read_bytes(), pickle_path.read_bytes()
    if expected_hashes is not None:
        for path, blob in [(jsonl_path, jsonl), (pickle_path, serialized)]:
            if digest(blob) != expected_hashes.get(path.name):
                raise ValueError(f"SHA-256 mismatch in {path.name}")
    records = [json.loads(line) for line in jsonl.decode("utf-8").split("\n") if line.strip()]
    # Inspect only the paired coursework PKL. Prefer JSONL for external data.
    documents = CourseworkUnpickler(BytesIO(serialized)).load()
    if not isinstance(documents, list) or not records or len(records) != len(documents):
        raise ValueError("JSONL and PKL must contain the same positive number of records")
    for row, doc in zip(records, documents, strict=True):
        if (
            type(doc) is not SimpleNamespace or set(vars(doc)) != {"page_content", "metadata"}
            or not isinstance(row, dict) or set(row) != {"chunk_id", "text", "metadata"}
            or not isinstance(row["metadata"], dict)
            or row["chunk_id"] != row["metadata"].get("chunk_id")
            or row["text"] != doc.page_content or row["metadata"] != doc.metadata
        ):
            raise ValueError("JSONL and PKL differ in schema, ID, text or metadata")
    return records


def write_pair(records, jsonl_path, pickle_path):
    if not records:
        raise ValueError("Refusing empty coursework export")
    payloads = encode_pair(records)
    hashes = {}
    for path, blob in zip((jsonl_path, pickle_path), payloads, strict=True):
        path.write_bytes(blob)
        hashes[path.name] = digest(blob)
    if read_pair(jsonl_path, pickle_path, hashes) != records:
        raise ValueError("Export verification failed")
    return hashes


def export_raw(root):
    records, sources, comparisons = build(root)
    assert build(root) == (records, sources, comparisons)
    data = root / "data"
    hashes = write_pair(records, data / "prepared_chunks.jsonl", data / "chunks.pkl")
    manifest = {
        "schema_version": 1, "historical_git_base": BASE_COMMIT, "transformation": METHOD,
        "max_chars": SIZE, "compatibility_type": "types.SimpleNamespace", "pickle_protocol": 4,
        "source_hash_method": "SHA-256 over repository source bytes with CRLF/CR canonicalized to LF",
        "record_count": len(records), "source_counts": dict(Counter(r["metadata"]["source"] for r in records)),
        "sources": sources, "comparison": comparisons, "output_sha256": hashes,
        "lineage": [{"chunk_id": r["chunk_id"], "text_sha256": digest(r["text"].encode("utf-8")),
                     **r["metadata"]} for r in records],
    }
    write_json(data / "week3_corpus_manifest.json", manifest)
    return manifest
