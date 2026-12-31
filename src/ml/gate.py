"""Measured, fail-closed release gate shared by local tests and cloud evaluation."""
from dataclasses import dataclass
from typing import Mapping, Sequence

import numpy as np
from sklearn.metrics import average_precision_score, precision_recall_fscore_support

from .contract import FLAWS, OUTPUTS, SCORE_THRESHOLD


@dataclass(frozen=True)
class GateConfig:
    macro_ap: float = 0.60
    unrec_recall: float = 0.75
    unrec_precision: float = 0.45
    # Small screened regression subsets must have both positive and negative support.
    min_class_support: int = 10


def evaluate(targets: Sequence[Mapping], scores: Sequence[Mapping], config=GateConfig()):
    """Evaluate all seven exact labels at the original operating threshold.

    Unusable/missing labels or nonfinite scores abort instead of silently
    excluding a label from the macro mean.
    """
    if len(targets) != len(scores) or not len(targets):
        raise ValueError("Targets and scores must contain equal nonzero rows")
    if any(set(row) != set(OUTPUTS) for row in [*targets, *scores]):
        raise ValueError("Every row must contain all seven output keys")
    if config.min_class_support < 1 or not all(
        0 <= x <= 1 for x in (config.macro_ap, config.unrec_recall, config.unrec_precision)
    ):
        raise ValueError("Invalid gate configuration")
    y = np.asarray([[row[k] for k in OUTPUTS] for row in targets], dtype=float)
    s = np.asarray([[row[k] for k in OUTPUTS] for row in scores], dtype=float)
    if not np.isin(y, [0, 1]).all():
        raise ValueError("Labels must be binary")
    if not np.isfinite(s).all() or (s < 0).any() or (s > 1).any():
        raise ValueError("Scores must be finite probabilities")
    per_label = {}
    for j, code in enumerate(OUTPUTS):
        n_pos = int(y[:, j].sum())
        n_neg = len(y) - n_pos
        if min(n_pos, n_neg) < config.min_class_support:
            raise ValueError(f"Insufficient positive/negative evaluation support for {code}")
        p, r, f1, _ = precision_recall_fscore_support(
            y[:, j], s[:, j] >= SCORE_THRESHOLD, average="binary", zero_division=0
        )
        per_label[code] = {
            "ap": float(average_precision_score(y[:, j], s[:, j])),
            "precision": float(p), "recall": float(r), "f1": float(f1),
            "positives": n_pos, "negatives": n_neg,
        }
    metrics = {
        "macro_ap": float(np.mean([per_label[code]["ap"] for code in FLAWS])),
        "unrec_recall": per_label["UNREC"]["recall"],
        "unrec_precision": per_label["UNREC"]["precision"],
    }
    limits = {
        "macro_ap": config.macro_ap, "unrec_recall": config.unrec_recall,
        "unrec_precision": config.unrec_precision,
    }
    checks = {key: metrics[key] >= limit for key, limit in limits.items()}
    return {
        "schema_version": 1,
        "n": len(y),
        "score_threshold": SCORE_THRESHOLD,
        "min_class_support": config.min_class_support,
        "metrics": metrics, "thresholds": limits, "checks": checks,
        "passed": all(checks.values()), "per_label": per_label,
    }
