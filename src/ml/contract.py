"""Fixed prediction and label contract carried over from the capstone."""
FLAWS = ("BLR", "BRT", "DRK", "FRM", "OBS", "ROT")
OUTPUTS = FLAWS + ("UNREC",)
SCORE_THRESHOLD = 0.5
