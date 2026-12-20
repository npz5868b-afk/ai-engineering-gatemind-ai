"""Read-only adapter for the three Lab 5 checkpoints and a sealed private cohort."""

import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import hashlib
import importlib
import json
from pathlib import Path
import platform
import re
import statistics
import sys
import time


ROOT = Path(__file__).resolve().parents[1]
EVAL = ROOT / "evaluation"
COUNTS = {"bona_fide": 4, "mobile_replay": 3, "display_replay": 3}
IDS = ("mobile23", "frozen15", "partial16")
APPROVAL_FIELDS = (
    "consent_verified", "local_coursework_permitted", "independent_capture_verified",
    "excluded_from_training_tuning_and_selection", "not_reserved_for_fyp",
)
FIELDS = (
    "model", "checkpoint_sha256", "id", "category", "ground_truth", "status", "attempted",
    "prediction", "spoof_score", "correct", "inference_ms", "failure",
)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")


def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def verified(path, expect):
    if digest(path) != expect:
        raise ValueError(f"Hash mismatch for {path.name}")
    return path


def load_spec(path=EVAL / "week5_private_eval.json"):
    rows = read_json(path)
    if len(rows) != 10 or len({row["id"] for row in rows}) != 10:
        raise ValueError("The public design must have exactly ten distinct slots")
    if Counter(row["category"] for row in rows) != COUNTS:
        raise ValueError("The public design must have 4 bona fide, 3 mobile and 3 display replay slots")
    return rows


def inspect_private(folder, spec):
    folder = folder.resolve(strict=True)
    if folder.is_relative_to(ROOT.resolve()) or any(
        part.casefold() in {"celeba-spoof", "pad009b_hybrid", "pad009c_transfer",
                           "pad012", "pad013", "test_assets", "sealed"}
        for part in folder.parts
    ):
        raise ValueError("Use a separate authorised coursework folder")
    approval_path = folder / "approval.json"
    roster_path = folder / "samples.csv"
    policy = read_json(approval_path)
    if policy.get("authorization_basis") == "publisher_public_license":
        review = read_json(folder / "overlap_review.json")
        if not (
            policy.get("dataset") == "AxonData/face-anti-spoofing-dataset"
            and policy.get("license") == "CC-BY-NC-4.0"
            and policy.get("source_license_verified") is True
            and policy.get("local_coursework_permitted") is True
            and policy.get("not_reserved_for_fyp") is True
            and review.get("exact_matches") == 0
            and review.get("unresolved_near_candidates") == 0
            and review.get("development_rows_checked", 0) >= 494189
            and review.get("decision") == "coursework_permitted_with_limits"
            and policy.get("overlap_review_sha256") == digest(folder / "overlap_review.json")
            and policy.get("selection_sha256") == digest(folder / "selection.json")
        ):
            raise ValueError("Public preview eligibility evidence is incomplete")
    elif any(policy.get(field) is not True for field in APPROVAL_FIELDS):
        raise ValueError("The owner has not confirmed all consent, use and independence conditions")
    if not all(isinstance(policy.get(key), str) and policy[key].strip()
               for key in ("reviewer", "reviewed_on", "collection_or_source")):
        raise ValueError("Add a private reviewer, date and collection/source reference")
    with roster_path.open(encoding="utf-8-sig", newline="") as file:
        roster = list(csv.DictReader(file))
    by_id = {row["id"]: row for row in roster}
    if len(roster) != 10 or set(by_id) != {row["id"] for row in spec}:
        raise ValueError("Private CSV must map all ten slots exactly once")
    groups, seen, rows = set(), set(), []
    for slot in spec:
        row = by_id[slot["id"]]
        if row["category"] != slot["category"] or not row.get("truth_source", "").strip():
            raise ValueError("Private label or truth evidence differs from the design")
        group = row.get("presentation_id", "").strip()
        if not group or group in groups:
            raise ValueError("Each item must be a distinct presentation")
        groups.add(group)
        file = (folder / row["filename"]).resolve(strict=True)
        if not file.is_relative_to(folder) or file.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
            raise ValueError("Image must be a JPEG or PNG inside the private cohort folder")
        sha = digest(file)
        if sha in seen:
            raise ValueError("Exact duplicate image in the cohort")
        seen.add(sha)
        box = [float(row[f"roi_{k}"]) for k in ("x", "y", "w", "h")]
        x, y, width, height = box
        if not (0 <= x < 224 and 0 <= y < 224 and width > 0 and height > 0
                and x + width <= 224 and y + height <= 224):
            raise ValueError("ROI must be positive and inside the 224-reference grid")
        rows.append({**slot, "file": file, "hash": sha, "box": box,
                     "ground_truth": "bona_fide" if slot["category"] == "bona_fide" else "spoof"})
    seal = {
        "protocol": "SAIA3113-topic5-v2", "spec_sha256": digest(EVAL / "week5_private_eval.json"),
        "approval_sha256": digest(approval_path), "roster_sha256": digest(roster_path),
        "inputs": {row["id"]: row["hash"] for row in rows},
    }
    return rows, seal


def candidate_sources(config, fyp_root, weights, name):
    row = config["candidates"][name]
    checkpoint = verified(fyp_root / row["checkpoint"], row["sha256"])
    bundle = config["mobile"] if name == "mobile23" else config["fs_vfm"]
    for rel, sha in bundle["files"].items():
        verified(fyp_root / rel, sha)
    if name != "mobile23":
        verified(weights / bundle["foundation_name"], bundle["foundation_sha256"])
    return row, checkpoint, bundle


def load_model(config, fyp_root, weights, name):
    import torch

    row, checkpoint, bundle = candidate_sources(config, fyp_root, weights, name)
    with torch.no_grad():
        if name == "mobile23":
            sys.path.insert(0, str((fyp_root / bundle["trainer"]).parent))
            module = importlib.import_module("pad008_train")
            payload = torch.load(checkpoint, map_location="cpu", weights_only=True)
            if payload["epoch"] != row["epoch"]:
                raise ValueError("PAD008 epoch differs from lock")
            model = module.DualBranchPAD(None)
            model.load_state_dict(payload["model_state_dict"], strict=True)
            model.eval().requires_grad_(False)
            from torchvision import transforms

            transform = transforms.Compose([
                transforms.Resize((224, 224)), transforms.ToTensor(),
                transforms.Normalize(module.MEAN, module.STD),
            ])
            return model, lambda image, box: (
                transform(image).unsqueeze(0),
                transform(image.crop(module.crop_bounds(box, *image.size))).unsqueeze(0),
            )

        import numpy as np

        archive = fyp_root / bundle["archive"]
        source = archive / "source" / "original"
        sys.path.insert(0, str(source))
        core = importlib.import_module("pad010d_core")
        model_source = importlib.import_module("pad010a_model")
        policy = read_json(source / "experiment.json")
        with np.load(archive / "run" / "scaler.npz", allow_pickle=False) as scaler:
            mean, scale = scaler["mean"], scaler["scale"]
        encoder = core.foundation(weights, policy)
        model = core.Arm(encoder, row["arm"], mean, scale, policy["seed"])
        marker_path = checkpoint.with_name("epoch.json")
        marker = read_json(verified(marker_path, row["marker_sha256"]))
        payload = torch.load(checkpoint, map_location="cpu", weights_only=True)
        if marker["epoch"] != row["epoch"] or core.digest(payload["binding"]) != marker["binding_sha256"]:
            raise ValueError("PAD010D epoch or binding differs from lock")
        core.restore(checkpoint.parent, marker, model, None, payload["binding"], torch.device("cpu"))
        model.eval().requires_grad_(False)
        return model, lambda image, box: (model_source.preprocess(image).unsqueeze(0),)


def runtime():
    import torch
    import torchvision
    from PIL import __version__ as pillow

    return {
        "python": platform.python_version(), "platform": platform.system(),
        "torch": str(torch.__version__), "torchvision": torchvision.__version__, "pillow": pillow,
        "device": "CPU", "threads": torch.get_num_threads(), "precision": "FP32", "batch": 1,
        "inference_boundary": "Model forward only after decoded RGB conversion and model-specific preprocessing",
        "provider_calls": 0, "energy_or_local_tco": None,
    }


def diagnose():
    import torch
    from PIL import Image

    torch.set_num_threads(4)
    return torch, Image, runtime()


def load_audit(config, fyp, weights):
    import gc

    _, _, environment = diagnose()
    result = {"purpose": "checkpoint restore only", "scored_inputs": 0, "runtime": environment, "candidates": {}}
    for name in IDS:
        start = time.perf_counter()
        row = config["candidates"][name]
        try:
            model, prep = load_model(config, fyp, weights, name)
            result["candidates"][name] = {
                "status": "restored", "sha256": row["sha256"], "epoch": row["epoch"],
                "parameters": sum(p.numel() for p in model.parameters()),
                "restore_seconds": round(time.perf_counter() - start, 3),
            }
            del model, prep
            gc.collect()
        except Exception as error:
            result["candidates"][name] = {"status": "restore_error", "exception_type": type(error).__name__}
            print(f"{name}: {type(error).__name__}: {error}", file=sys.stderr)
    return result


def metrics(rows):
    good = [r for r in rows if r["status"] == "OK"]
    attempted = sum(bool(r["attempted"]) for r in rows)
    errors = sum(r["status"] == "ERROR" for r in rows)

    def ratio(num, den):
        return num / den if den else None

    def rate(group, positive):
        return ratio(sum(r["prediction"] == positive for r in group), len(group))

    live = [r for r in good if r["ground_truth"] == "bona_fide"]
    spoof = [r for r in good if r["ground_truth"] == "spoof"]
    bpcer, apcer = rate(live, "spoof"), rate(spoof, "bona_fide")
    return {
        "planned": len(rows), "attempted": attempted, "completed": len(good), "scored": len(good),
        "errors": errors, "accuracy_scored": ratio(sum(r["correct"] for r in good), len(good)),
        "correct_over_planned": ratio(sum(r["correct"] for r in good), len(rows)) if attempted else None,
        "apcer": apcer, "bpcer": bpcer, "acer": (apcer + bpcer) / 2 if apcer is not None and bpcer is not None else None,
        "median_forward_ms": statistics.median(r["inference_ms"] for r in good) if good else None,
        "by_category": {category: {
            "planned": sum(r["category"] == category for r in rows),
            "scored": len(group),
            "error_rate_scored": rate(group, "spoof" if category == "bona_fide" else "bona_fide"),
        } for category in COUNTS for group in [[r for r in good if r["category"] == category]]},
    }


def base_row(config, name, item):
    return {"model": name, "checkpoint_sha256": config["candidates"][name]["sha256"],
            "id": item["id"], "category": item["category"], "ground_truth": item.get("ground_truth")}


def blocked_rows(config, spec):
    return [{**base_row(config, name, item), "status": "Not Tested", "attempted": False,
             "failure": "No authorised independent coursework cohort"} for name in IDS for item in spec]


def evaluate(config, spec, fyp, weights, folder):
    records, expected = inspect_private(folder, spec)
    if read_json(folder / "cohort.lock.json") != expected:
        raise ValueError("Private cohort lock differs from the pre-scoring proof")
    torch, image_module, environment = diagnose()
    outcomes = []
    for name in IDS:
        try:
            model, transform = load_model(config, fyp, weights, name)
        except Exception as error:
            outcomes.extend({**base_row(config, name, item), "status": "ERROR", "attempted": False,
                             "failure": f"restore:{type(error).__name__}"} for item in records)
            continue
        for item in records:
            row = base_row(config, name, item)
            stage = "input"
            try:
                verified(item["file"], item["hash"])
                with image_module.open(item["file"]) as src:
                    image = src.convert("RGB")
                # Apply the original PAD004 size limit, then each checkpoint's inference transforms.
                image.thumbnail((448, 448), image_module.Resampling.LANCZOS)
                payload = transform(image, item["box"])
                stage = "forward"
                with torch.inference_mode():
                    start = time.perf_counter_ns()
                    logits = model(*payload)
                    latency_ms = (time.perf_counter_ns() - start) / 1e6
                    if tuple(logits.shape) != (1, 2) or not torch.isfinite(logits).all().item():
                        raise ValueError("Invalid logits")
                    prediction = "spoof" if logits[0, 1] > logits[0, 0] else "bona_fide"
                    score = logits.softmax(dim=1)[0, 1].item()
                outcomes.append({**row, "status": "OK", "attempted": True, "prediction": prediction,
                                 "spoof_score": score, "correct": int(prediction == row["ground_truth"]),
                                 "inference_ms": latency_ms})
            except Exception as error:
                outcomes.append({**row, "status": "ERROR", "attempted": True,
                                 "failure": f"{stage}:{type(error).__name__}"})
        del model, transform
    return outcomes, environment


def save_results(output_dir, rows, environment):
    output_dir.mkdir(parents=True, exist_ok=True)
    with (output_dir / "week5_evaluation_results.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    status = "HOLD" if environment is None else "executed_review_required"
    write_json(output_dir / "week5_evaluation_summary.json", {
        "status": status, "runtime": environment, "source": "week5_evaluation_results.csv",
        "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
        "spec_sha256": digest(EVAL / "week5_private_eval.json"),
        "models": {name: metrics([r for r in rows if r["model"] == name]) for name in IDS},
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("blocked", "audit-load", "seal", "evaluate"))
    parser.add_argument("--fyp-root", type=Path)
    parser.add_argument("--weights", type=Path)
    parser.add_argument("--cohort", type=Path)
    parser.add_argument("--output-dir", type=Path, default=EVAL)
    args = parser.parse_args()
    spec = load_spec()
    config = read_json(EVAL / "week5_model_candidates.json")
    if args.command == "blocked":
        save_results(args.output_dir, blocked_rows(config, spec), None)
    elif args.command == "audit-load":
        if not (args.fyp_root and args.weights):
            parser.error("audit-load requires --fyp-root and --weights")
        args.output_dir.mkdir(parents=True, exist_ok=True)
        write_json(args.output_dir / "week5_checkpoint_audit.json", load_audit(config, args.fyp_root, args.weights))
    else:
        if not args.cohort:
            parser.error("seal and evaluate require --cohort")
        if args.command == "seal":
            _, lock = inspect_private(args.cohort, spec)
            path = args.cohort / "cohort.lock.json"
            with path.open("x", encoding="utf-8", newline="\n") as file:
                json.dump(lock, file, indent=2)
        else:
            if not (args.fyp_root and args.weights):
                parser.error("evaluate requires --fyp-root and --weights")
            if args.output_dir.resolve().is_relative_to(ROOT.resolve()):
                parser.error("Write genuine per-item outputs outside the coursework repository")
            rows, environment = evaluate(config, spec, args.fyp_root, args.weights, args.cohort)
            save_results(args.output_dir, rows, environment)


if __name__ == "__main__":
    main()
