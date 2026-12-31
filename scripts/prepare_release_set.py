"""Build an explicitly screened, hash-pinned evaluation subset on authorized storage.

Use plan() to select only by existing labels, before model predictions, and
export() only after reviewing every candidate in the private review.csv.
No network access and no upload are performed.
"""
import argparse
import csv
import hashlib
import io
import json
import random
import tempfile
from pathlib import Path

from PIL import Image

OUTPUTS = ("BLR", "BRT", "DRK", "FRM", "OBS", "ROT", "UNREC")
PARTITION_SEED = 42
SELECTION_SEED = 20261231
BASE_SIZE = 180
PLAN_SUPPORT = 20
EXPORT_SUPPORT = 10
MAX_SOURCE_BYTES = 10 * 1024 * 1024
MAX_PIXELS = 25_000_000


def digest(data):
    return hashlib.sha256(data).hexdigest()


def source_path(root, name):
    if not isinstance(name, str) or Path(name).name != name or name in ("", ".", ".."):
        raise ValueError("Unsafe annotation filename")
    root = root.resolve()
    p = (root / name).resolve()
    if p.parent != root:
        raise ValueError("Unsafe image path")
    return p


def read_image(root, name):
    p = source_path(root, name)
    with p.open("rb") as f:
        raw = f.read(MAX_SOURCE_BYTES + 1)
    if not 0 < len(raw) <= MAX_SOURCE_BYTES:
        raise ValueError("Source image exceeds byte limit")
    return raw


def load_records(annotation_bytes):
    rows = json.loads(annotation_bytes)
    if not isinstance(rows, list) or not rows or len(rows) % 2:
        raise ValueError("Expected a nonempty even-sized capstone val.json list")
    names = set()
    result = []
    for row in rows:
        name = row["image"]
        if not isinstance(name, str) or Path(name).name != name or not name or name in (".", "..") or name in names:
            raise ValueError("Invalid or duplicate annotation image name")
        names.add(name)
        votes = [row.get("flaws", {}).get(k, 0) for k in OUTPUTS[:-1]] + [row.get("unrecognizable", 0)]
        if any(type(v) is not int or not 0 <= v <= 5 for v in votes):
            raise ValueError("Expected integer vote counts between zero and five")
        result.append({"source_file": name, "labels": dict(zip(OUTPUTS, [int(v >= 2) for v in votes]))})
    # Exactly the student's capstone val/test split, not a new held-out test.
    result.sort(key=lambda row: row["source_file"])
    random.Random(PARTITION_SEED).shuffle(result)
    return result[:len(result) // 2]


def support(rows):
    return {k: {"positive": sum(row["labels"][k] for row in rows),
                "negative": len(rows) - sum(row["labels"][k] for row in rows)}
            for k in OUTPUTS}


def select_candidates(records, base_size=BASE_SIZE, min_support=PLAN_SUPPORT):
    if not 1 <= base_size <= len(records) or min_support < 1:
        raise ValueError("Invalid candidate count")
    pool = list(records)
    random.Random(SELECTION_SEED).shuffle(pool)
    selected = pool[:base_size]
    used = {row["source_file"] for row in selected}
    # Supplement rare positive/negative classes using labels only, not scores.
    for k in OUTPUTS:
        for val in (1, 0):
            count = sum(row["labels"][k] == val for row in selected)
            for row in pool:
                if count >= min_support:
                    break
                if row["source_file"] not in used and row["labels"][k] == val:
                    selected.append(row)
                    used.add(row["source_file"])
                    count += 1
            if count < min_support:
                raise ValueError(f"Insufficient annotation support for {k}")
    return selected


def plan(annotations, image_dir, review_dir, base_size=BASE_SIZE, min_support=PLAN_SUPPORT):
    annotations, image_dir, review_dir = map(Path, (annotations, image_dir, review_dir))
    annotation_bytes = annotations.read_bytes()
    records = load_records(annotation_bytes)
    selected = select_candidates(records, base_size, min_support)
    candidates = []
    unreadable = 0
    for i, row in enumerate(selected, 1):
        # File failures are recorded, not silently substituted after evaluation.
        try:
            raw = read_image(image_dir, row["source_file"])
            sha = digest(raw)
            with Image.open(io.BytesIO(raw)) as im:
                if im.format not in ("JPEG", "PNG") or getattr(im, "n_frames", 1) != 1 or im.width * im.height > MAX_PIXELS:
                    raise ValueError("Unsupported image")
                im.verify()
            status = ""
        except (OSError, ValueError, Image.DecompressionBombError):
            sha, status = None, "reject"
            unreadable += 1
        candidates.append(dict(row, candidate_id=f"sample_{i:04d}", source_sha256=sha, initial_decision=status))
    review_dir.mkdir(parents=True, exist_ok=False)
    plan_doc = {
        "schema_version": 1, "annotation_sha256": digest(annotation_bytes),
        "partition": "capstone validation half of val.json (not independent holdout)",
        "partition_seed": PARTITION_SEED, "selection_seed": SELECTION_SEED,
        "base_size": base_size, "target_support": min_support, "candidates": candidates,
    }
    (review_dir / "plan.json").write_text(json.dumps(plan_doc, indent=2) + "\n", encoding="utf-8")
    with (review_dir / "review.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["candidate_id", "source_file", "decision"])
        writer.writeheader()
        for row in candidates:
            writer.writerow({"candidate_id": row["candidate_id"], "source_file": row["source_file"],
                             "decision": row["initial_decision"]})
    return {"candidates": len(candidates), "unreadable_auto_rejects": unreadable,
            "annotation_support_before_screening": support(candidates)}


def export(review_dir, image_dir, output_dir, min_support=EXPORT_SUPPORT):
    review_dir, image_dir, output_dir = map(Path, (review_dir, image_dir, output_dir))
    if output_dir.exists():
        raise FileExistsError("Refusing to overwrite an existing evaluation export")
    plan_bytes = (review_dir / "plan.json").read_bytes()
    plan_doc = json.loads(plan_bytes)
    candidates = plan_doc["candidates"]
    planned = {r["candidate_id"]: r for r in candidates}
    with (review_dir / "review.csv").open(newline="", encoding="utf-8") as f:
        review = list(csv.DictReader(f))
    if len(review) != len(candidates) or len({r["candidate_id"] for r in review}) != len(candidates):
        raise ValueError("Each candidate must have exactly one review row")
    approved = []
    for row in review:
        candidate = planned[row["candidate_id"]]
        if row["source_file"] != candidate["source_file"]:
            raise ValueError("Review row does not match the frozen plan")
        decision = row["decision"].strip().lower()
        if decision not in ("approve", "reject"):
            raise ValueError("Complete every review decision: approve or reject")
        if decision == "approve":
            if candidate["source_sha256"] is None:
                raise ValueError("Cannot approve an unreadable candidate")
            approved.append(candidate)
    counts = support(approved)
    if any(min(x.values()) < min_support for x in counts.values()):
        raise ValueError(f"Insufficient screened class support: {counts}. Plan additional candidates before model evaluation.")

    output_dir.parent.mkdir(parents=True, exist_ok=True)
    # A partial/failed export is never published under output_dir.
    with tempfile.TemporaryDirectory(dir=output_dir.parent, prefix=".release-") as temp:
        staging = Path(temp) / "ready"
        images = staging / "images"
        images.mkdir(parents=True)
        hashes = set()
        with (staging / "manifest.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["file", "sha256", *OUTPUTS])
            writer.writeheader()
            for candidate in approved:
                raw = read_image(image_dir, candidate["source_file"])
                if digest(raw) != candidate["source_sha256"]:
                    raise ValueError("Source image changed after planning/review")
                with Image.open(io.BytesIO(raw)) as im:
                    if im.format not in ("JPEG", "PNG") or getattr(im, "n_frames", 1) != 1 or im.width * im.height > MAX_PIXELS:
                        raise ValueError("Image exceeds decoding policy")
                    rgb = im.convert("RGB")
                    # Preserve raw orientation, exact capstone LANCZOS long-edge
                    # resize. Export losslessly; no original metadata or names.
                    scale = 224 / max(rgb.size)
                    size = (max(1, round(rgb.width * scale)), max(1, round(rgb.height * scale)))
                    resized = rgb.resize(size, Image.Resampling.LANCZOS)
                    clean = Image.new("RGB", resized.size)
                    clean.paste(resized)
                    fname = candidate["candidate_id"] + ".png"
                    path = images / fname
                    clean.save(path, format="PNG")
                    sha = digest(path.read_bytes())
                if sha in hashes:
                    raise ValueError("Duplicate exported image pixels/bytes; review plan")
                hashes.add(sha)
                writer.writerow({"file": fname, "sha256": sha, **candidate["labels"]})
        summary = {
            "schema_version": 1, "annotation_sha256": plan_doc["annotation_sha256"],
            "private_plan_sha256": digest(plan_bytes), "partition": plan_doc["partition"],
            "partition_seed": plan_doc["partition_seed"], "selection_seed": plan_doc["selection_seed"],
            "base_size": plan_doc["base_size"], "target_support_before_screening": plan_doc["target_support"],
            "planned_count": len(candidates), "approved_count": len(approved), "rejected_count": len(candidates)-len(approved),
            "label_support": counts, "manifest_sha256": digest((staging / "manifest.csv").read_bytes()),
            "limitations": "Label-supplemented and human-screened regression set; not representative or independent. No model predictions used for selection.",
            "privacy": "Human approval required; no automatic guarantee. Original orientation preserved; lossless RGB PNG, 224px long edge; source names and metadata omitted.",
        }
        (staging / "selection.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        staging.rename(output_dir)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    p = sub.add_parser("plan")
    p.add_argument("--annotations", required=True)
    p.add_argument("--images", required=True)
    p.add_argument("--review-dir", required=True)
    p.add_argument("--base-size", type=int, default=BASE_SIZE)
    p.add_argument("--target-support", type=int, default=PLAN_SUPPORT)
    e = sub.add_parser("export")
    e.add_argument("--review-dir", required=True)
    e.add_argument("--images", required=True)
    e.add_argument("--output-dir", required=True)
    args = parser.parse_args()
    result = (plan(args.annotations, args.images, args.review_dir, args.base_size, args.target_support)
              if args.action == "plan" else export(args.review_dir, args.images, args.output_dir))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
