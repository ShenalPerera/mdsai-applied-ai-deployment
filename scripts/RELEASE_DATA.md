# Prepare the small release-regression dataset in Colab

Use the university-authorized Colab runtime. Confirm dataset licence and university permission before transferring screened images to the AWS project. Do not share the Drive folder, review records, raw photos or notebook outputs.

The plan uses the original capstone *validation half* of the official `val.json` (sorted filenames, seed 42 split). It begins with 180 random examples (fixed selection seed), supplements under-supported classes to 20 candidate positives/negatives using labels only, and records the plan **before any new model predictions**. Human privacy screening may change the label distribution; report the final support and do not call this a representative or independent test set.

1. Obtain `prepare_release_set.py` and `review_release_set.py` from this folder. Upload those two scripts to Colab (no access token needed).
2. Set paths to the existing extracted `annotations/val.json` and `images/val`.
3. Create the plan:
```python
from pathlib import Path
from prepare_release_set import plan, export
from review_release_set import review_next
DATA = Path("/content/drive/MyDrive/REPLACE_WITH_YOUR_CAPSTONE_DATA_PATH")
REVIEW = Path("/content/private_release_review")
OUT = Path("/content/release_eval")
print(plan(DATA / "annotations/val.json", DATA / "images/val", REVIEW))
```
4. Run and repeat this cell for every batch until all decisions are saved.
```python
review_next(REVIEW, DATA / "images/val", size=12)
```
Inspect originals at full resolution for uncertain details or reject the image. Record only privacy decisions, not scores or expected accuracy. Never approve an image with identifying content or if unsure. Clear notebook outputs. Keep the private review plan/CSV only in authorized storage.
5. Export approved images (the script fails closed on unfinished reviews, changed images, duplicate encoded content or insufficient positive/negative support):
```python
summary = export(REVIEW, DATA / "images/val", OUT)
print(summary)
```
The export contains only anonymous filenames, labels, image byte hashes, selection summary, and approved, metadata-free RGB PNGs resized losslessly at the capstone's native-orientation 224px long edge. This minimizes data while preserving equivalent letterboxing. Human review is essential; removing metadata alone does not eliminate PII in pixels.
6. Verify the summary and permission before packing only `release_eval/` for S3. Never package the original source images, `private_release_review/` or notebook outputs with the export.

The unit test uses fabricated color images; no actual VizWiz privacy screening or model evaluation has been run by this helper yet.
