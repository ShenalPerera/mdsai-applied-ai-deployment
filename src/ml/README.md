# Model release implementation — candidate evaluation

The architecture, output order, padding, resize and normalisation come from the student's existing capstone. No ImageNet weights are downloaded; the original seed-42 fine-tuned state dict is loaded strictly, after verifying its expected SHA-256. The dataset is not downloaded automatically or committed. Checkpoint compatibility and actual evaluation were verified by the local negative control and successful cloud releases; see [version 2 evidence](../../evidence/deployment-demo-2026-12-31.md).

## Required inputs (local/private)

Follow [Colab release dataset preparation](../../scripts/RELEASE_DATA.md) for a deterministic, label-supplemented subset and explicit privacy screening.

1. Obtain the original trusted `best.pt` from the capstone's documented Google Drive link and record its SHA-256.
2. Prepare a fixed privacy-screened and licence-compliant regression dataset, with positive and negative support for every output. Do not use real personal information, sensitive photos, or identifying filenames. Use local aliases and strip metadata **without** applying EXIF orientation. Document the selected partition, screening, label origin (>=2 votes), and dataset limitations. This is a regression set, not a newly independent holdout.
3. Create `manifest.csv` with one row per unique image, exactly these columns:

```csv
file,sha256,BLR,BRT,DRK,FRM,OBS,ROT,UNREC
```

Image hashes refer to the exact private, screened files evaluated. All seven labels are binary. Do not fabricate labels. The gate requires at least ten positives and ten negatives for *each* output; this is a provisional minimum support rule, not a statistical sufficiency claim.

## Unit checks

```bash
python -m unittest discover -s tests -v
```

These require Pillow, NumPy and scikit-learn. Synthetic score and image tests verify the release decision, input orientation and bounds, not predictive performance.

## Actual evaluation (after selecting compatible pinned CPU dependencies)

From repository root, after installing a patched compatible PyTorch/torchvision pair, Pillow, NumPy and scikit-learn:

```bash
python -m src.ml.evaluate --checkpoint checkpoints/best.pt \
  --sha256 "$CHECKPOINT_SHA256" --manifest data/manifest.csv \
  --images data/images --output artifacts/evaluation.json
```

Use the same command with `--bad-candidate --output artifacts/local-negative-control.json` to evaluate an actual underperforming candidate with deterministic randomised heads on the same dataset. The diagnostic candidate must never be registered; if it unexpectedly passes the metric gate, investigate instead of claiming rejection.

The evaluation records the per-label metrics, aggregate gates, checkpoint hash, manifest hash and registration eligibility. A successful process exit alone is not a passing gate. The [SageMaker pipeline](../../infra/pipeline_definition.py) conditions registration on all thresholds and valid measured output. No model artifact or result from a synthetic test should be passed off as actual model evaluation.
