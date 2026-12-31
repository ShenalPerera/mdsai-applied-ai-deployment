"""SageMaker Processing: evaluate, and package exactly the verified checkpoint."""
import argparse
import hashlib
import json
from pathlib import Path
import tarfile

from .evaluate import run
from .gate import GateConfig

ROOT = Path("/opt/ml/processing")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest-sha256", required=True)
    args = parser.parse_args()
    config = json.loads(Path("/opt/program/config/release.json").read_text())
    expected = config["model"]["checkpoint_sha256"]
    gate = config["release_gate"]
    assert gate == {**vars(GateConfig()), "score_threshold": 0.5}, "Config/code gate mismatch"
    checkpoint = ROOT / "checkpoint" / "best.pt"
    manifest = ROOT / "data" / "manifest.csv"
    selection = json.loads((ROOT / "data" / "selection.json").read_text())
    if hashlib.sha256(manifest.read_bytes()).hexdigest() != args.manifest_sha256 or selection["manifest_sha256"] != args.manifest_sha256:
        raise ValueError("Evaluation manifest hash mismatch")
    report_path = ROOT / "evaluation" / "evaluation.json"
    result = run(checkpoint, expected, manifest, ROOT / "data" / "images", report_path)
    if result["n"] != selection["approved_count"]:
        raise ValueError("Selection count does not match manifest")
    model_dir = ROOT / "model"
    model_dir.mkdir(parents=True, exist_ok=True)
    if result["eligible_for_registration"]:
        with tarfile.open(model_dir / "model.tar.gz", "w:gz") as tar:
            tar.add(checkpoint, arcname="best.pt")
        print("Eligible for registration, subject to separate manual approval")
    else:
        (model_dir / "not-eligible.txt").write_text("Evaluation gate did not pass.\n")
        print("Candidate not eligible for registration")
    print(json.dumps({"n": result["n"], "metrics": result["metrics"], "checks": result["checks"]}))


if __name__ == "__main__":
    main()
