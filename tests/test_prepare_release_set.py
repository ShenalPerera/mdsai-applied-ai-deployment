import csv
import json
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from scripts.prepare_release_set import plan, export, OUTPUTS
from src.ml.preprocessing import letterbox

class PrepareSetTests(unittest.TestCase):
    def test_plan_review_export_and_pixel_parity(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            src = root / "source"
            src.mkdir()
            rows = []
            for i in range(80):
                name = f"private_{i:03d}.png"
                im = Image.new("RGB", (50+i, 40), (i, 10, 50))
                im.save(src / name)
                votes = 2 if i % 2 else 0
                rows.append({"image": name, "flaws": {k: votes for k in OUTPUTS[:-1]}, "unrecognizable": votes})
            annotation = root / "val.json"
            annotation.write_text(json.dumps(rows))
            review = root / "review"
            summary = plan(annotation, src, review, base_size=12, min_support=5)
            self.assertGreaterEqual(summary["candidates"], 12)
            self.assertRaises(ValueError, export, review, src, root/"out", 3)
            with (review/"review.csv").open() as f:
                entries = list(csv.DictReader(f))
            for r in entries:
                r["decision"] = "approve"
            with (review/"review.csv").open("w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=["candidate_id","source_file","decision"])
                w.writeheader()
                w.writerows(entries)
            out = root / "out"
            res = export(review, src, out, min_support=3)
            self.assertEqual(res["approved_count"], len(entries))
            self.assertNotIn("private_", (out/"manifest.csv").read_text())
            for r in entries:
                self.assertNotIn(r["source_file"], (out/"selection.json").read_text())
            for r in entries:
                with Image.open(src/r["source_file"]) as raw, Image.open(out/"images"/(r["candidate_id"]+".png")) as cleaned:
                    self.assertEqual(letterbox(raw).tobytes(), letterbox(cleaned).tobytes())

if __name__ == "__main__":
    unittest.main()
