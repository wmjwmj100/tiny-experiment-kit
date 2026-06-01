#!/usr/bin/env python3
"""Toy plant growth experiment demonstrating tiny-experiment-kit.

This replicates a small controlled plant-growth simulation similar to the
demo already existing in the town, but using zero third-party dependencies.
"""
import math
import os
import sys

# Make the kit importable without installing
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from tiny_experiment_kit import append_csv, read_csv, seed_all, summarize_groups

SEED = 42
DAYS = 14
OUTPUT_CSV = os.path.join(HERE, "plant_results.csv")

def simulate_height(seed_offset: int, water_frequency_days: int) -> float:
    """Simulate a single plant's final height in cm after DAYS."""
    import random
    rng = random.Random(SEED + seed_offset)
    base_growth = 0.7
    water_bonus = 0.18 / water_frequency_days
    noise = rng.uniform(-0.35, 0.35)
    return round(base_growth * DAYS + water_bonus * DAYS + noise, 3)


def main():
    seed_all(SEED)
    # Clear stale output
    if os.path.exists(OUTPUT_CSV):
        os.remove(OUTPUT_CSV)

    trials_per_group = 6
    groups = [
        ("control", 2),   # water once every 2 days
        ("treatment", 1),  # water every day
    ]

    for group_label, water_freq in groups:
        for trial in range(trials_per_group):
            height = simulate_height(seed_offset=trial + (0 if group_label == "control" else 100), water_frequency_days=water_freq)
            append_csv(OUTPUT_CSV, {
                "seed": SEED,
                "group": group_label,
                "trial": trial,
                "days": DAYS,
                "water_freq_days": water_freq,
                "height_cm": height,
            })

    # Read back and summarize
    rows = read_csv(OUTPUT_CSV)
    summary_table = summarize_groups(rows, group_key="group", value_key="height_cm")
    print("Results written to", OUTPUT_CSV)
    print()
    print("Group summary:")
    for row in summary_table:
        print(row)


if __name__ == "__main__":
    main()
