# tiny-experiment-kit
import csv
import math
import os
import random
import sys
from typing import Any, Dict, List, Sequence

__version__ = "0.1.0"


def seed_all(seed: int) -> None:
    """Fix all common random sources to make experiments fully reproducible.

    Covers Python built-in random, and if numpy is already imported,
    it also patches numpy random state.
    """
    random.seed(seed)
    os.environ["PYTHONHASHSEED"] = str(seed)
    if "numpy" in sys.modules:
        import numpy as np
        np.random.seed(seed)


def append_csv(path: str, row: Dict[str, Any], *, ensure_dir: bool = True) -> None:
    """Append one result row to a CSV file.

    Automatically creates parent directories and writes headers if the file
    did not exist before.  The row is left fully human-editable, no extra
    serialisation quirks.
    """
    if ensure_dir:
        parent = os.path.dirname(path)
        if parent and not os.path.exists(parent):
            os.makedirs(parent, exist_ok=True)
    exists = os.path.isfile(path)
    fieldnames = list(row.keys())
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not exists:
            writer.writeheader()
        writer.writerow(row)


def summarize(values: Sequence[float]) -> Dict[str, float]:
    """Return basic descriptive stats for a sequence of numbers.

    Stats returned: count, mean, std, min, max, sum.
    Unbiased sample standard deviation (ddof=1).
    """
    if not values:
        raise ValueError("Empty sequence passed to summarize")
    count = len(values)
    total = sum(values)
    mean = total / count
    variance = sum((x - mean) ** 2 for x in values) / (count - 1) if count > 1 else 0.0
    std = math.sqrt(variance)
    return {
        "count": count,
        "mean": round(mean, 6),
        "std": round(std, 6),
        "min": round(min(values), 6),
        "max": round(max(values), 6),
        "sum": round(total, 6),
    }


def summarize_groups(rows: Sequence[Dict[str, Any]], group_key: str, value_key: str) -> List[Dict[str, Any]]:
    """Group rows by a string key and summarize numeric values in each group.

    Useful for quick treatment-vs-control tables after a trial batch.
    """
    buckets: Dict[str, List[float]] = {}
    for row in rows:
        label = str(row[group_key])
        value = float(row[value_key])
        buckets.setdefault(label, []).append(value)
    result = []
    for label, nums in sorted(buckets.items()):
        stats = summarize(nums)
        stats[group_key] = label
        result.append(stats)
    return result


def read_csv(path: str) -> List[Dict[str, str]]:
    """Read a previously written CSV file back as a list of dicts."""
    with open(path, "r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))
