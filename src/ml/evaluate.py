"""Evaluate hash-pinned weights on a privacy-screened release-regression set.

Manifest CSV columns: file, sha256, BLR, BRT, DRK, FRM, OBS, ROT, UNREC.
Each row is one already-screened, nonidentifying image, with binary labels
derived at the capstone's >=2 vote threshold. Input filenames are local aliases.
"""
import argparse
import csv
import hashlib
from io import StringIO
import json
from pathlib import Path

from .contract import OUTPUTS
from .gate import evaluate
from .preprocessing import MAX_IMAGE_BYTES, decode_image

REQUIRED_COLUMNS = {"file", "sha256", *OUTPUTS}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def run(checkpoint, expected_sha256, manifest, images, output, batch_size=8, bad_candidate=False):
    # Torch is needed only for a real evaluation, not gate/preprocessing unit tests.
    import torch
    from .model import load_model, predict_batch

    root = images.resolve()
    manifest_bytes = manifest.read_bytes()
    expected_manifest_sha = sha256(manifest_bytes)
    reader = csv.DictReader(StringIO(manifest_bytes.decode("utf-8"), newline=""))
    if len(reader.fieldnames or []) != len(REQUIRED_COLUMNS) or set(reader.fieldnames or []) != REQUIRED_COLUMNS:
        raise ValueError("Unexpected release-manifest columns")
    records = list(reader)
    if not records or not 1 <= batch_size <= 32:
        raise ValueError("Empty evaluation dataset or invalid batch size")

    model = load_model(checkpoint, expected_sha256)
    if bad_candidate:
        # A genuine diagnostic candidate: preserve backbone, randomise both
        # heads deterministically. Never package or register this candidate.
        torch.manual_seed(42)
        model.flaw_head.reset_parameters()
        model.unrec_head.reset_parameters()
        model.eval()
    targets, scores, batch, seen_paths, seen_hashes = [], [], [], set(), set()
    for row in records:
        if not row["file"] or any(row[k] not in ("0", "1") for k in OUTPUTS):
            raise ValueError("Invalid manifest row")
        path = (root / row["file"]).resolve()
        if not path.is_relative_to(root) or path in seen_paths:
            raise ValueError("Unsafe or duplicate image path")
        with path.open("rb") as f:
            payload = f.read(MAX_IMAGE_BYTES + 1)
        if len(payload) > MAX_IMAGE_BYTES:
            raise ValueError("Image exceeds input size policy")
        digest = sha256(payload)
        if digest != row["sha256"].lower() or digest in seen_hashes:
            raise ValueError("Image SHA-256 mismatch or duplicate content")
        seen_paths.add(path)
        seen_hashes.add(digest)
        batch.append(decode_image(payload))
        targets.append({k: int(row[k]) for k in OUTPUTS})
        if len(batch) == batch_size:
            scores.extend(predict_batch(model, batch))
            batch.clear()
    if batch:
        scores.extend(predict_batch(model, batch))
    result = evaluate(targets, scores)
    result.update({
        "checkpoint_sha256": expected_sha256.lower(),
        "manifest_sha256": expected_manifest_sha,
        "candidate": "randomised-heads-local-negative-control" if bad_candidate else "original-seed-42",
        "eligible_for_registration": not bad_candidate and result["passed"],
    })
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    if bad_candidate and result["passed"]:
        raise RuntimeError("Negative control unexpectedly passed; investigate, do not claim rejection")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--images", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--bad-candidate", action="store_true")
    args = parser.parse_args()
    result = run(args.checkpoint, args.sha256, args.manifest, args.images,
                 args.output, args.batch_size, args.bad_candidate)
    print(json.dumps({"passed": result["passed"], "eligible_for_registration": result["eligible_for_registration"],
                      "n": result["n"], "metrics": result["metrics"]}, allow_nan=False))


if __name__ == "__main__":
    main()
