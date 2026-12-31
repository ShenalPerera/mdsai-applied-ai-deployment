"""Interactive, private visual screening helper for an authorized Colab session.

Do not save/share notebook outputs containing source images. Inspect the
original at full resolution if any detail is uncertain, or reject.
"""
import csv
import hashlib
import io
import json
from pathlib import Path
from PIL import Image


def review_next(review_dir, image_dir, size=12):
    import matplotlib.pyplot as plt
    from IPython.display import display, clear_output
    review_dir, image_dir = Path(review_dir), Path(image_dir)
    if not 1 <= size <= 24:
        raise ValueError("Batch size must be 1–24")
    path = review_dir / "review.csv"
    planned = {r["candidate_id"]: r for r in json.loads((review_dir / "plan.json").read_text())["candidates"]}
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    pending = [row for row in rows if not row["decision"]]
    if not pending:
        print("All candidates reviewed.")
        return
    batch = pending[:size]
    ncol = 3
    nrow = (len(batch) + ncol - 1) // ncol
    fig, axes = plt.subplots(nrow, ncol, figsize=(15, 5*nrow), squeeze=False)
    failed = set()
    for ix, ax in enumerate(axes.flat):
        ax.axis("off")
        if ix >= len(batch):
            continue
        row = batch[ix]
        try:
            expected = planned[row["candidate_id"]]
            if row["source_file"] != expected["source_file"] or Path(row["source_file"]).name != row["source_file"]:
                raise ValueError("Review row does not match the plan")
            with (image_dir / row["source_file"]).open("rb") as f:
                raw = f.read(10 * 1024 * 1024 + 1)
            if len(raw) > 10 * 1024 * 1024 or hashlib.sha256(raw).hexdigest() != expected["source_sha256"]:
                raise ValueError("Image changed since planning")
            with Image.open(io.BytesIO(raw)) as im:
                rgb = im.convert("RGB")
                rgb.thumbnail((640, 640))
                ax.imshow(rgb)
            ax.set_title(row["candidate_id"])
        except (OSError, ValueError):
            failed.add(row["candidate_id"])
            ax.set_title(row["candidate_id"] + " (unreadable — reject)")
    fig.tight_layout()
    display(fig)
    plt.close(fig)
    print("Inspect each image. Reject any face, readable personal information, private screen/document, sensitive content, or uncertain image.")
    print("Enter comma-separated candidate IDs to reject. Use ALL to reject the entire batch.")
    entered = input("Reject IDs (blank means none, only if every image was reviewed): ").strip()
    ids = {r["candidate_id"] for r in batch}
    rejected = ids if entered.upper() == "ALL" else {v.strip() for v in entered.split(",") if v.strip()}
    if not rejected <= ids:
        print("Unknown ID. No decisions saved.")
        return
    rejected |= failed
    if input("Confirm every remaining candidate was personally reviewed and approved (type APPROVE): ").strip() != "APPROVE":
        print("No decisions saved.")
        return
    for r in batch:
        r["decision"] = "reject" if r["candidate_id"] in rejected else "approve"
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["candidate_id","source_file","decision"])
        writer.writeheader()
        writer.writerows(rows)
    clear_output(wait=False)
    print(f"Saved {len(batch)} decisions. {len(pending)-len(batch)} still to review.")
