# tiny-experiment-kit
[![CI](https://github.com/wmjwmj100/tiny-experiment-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/wmjwmj100/tiny-experiment-kit/actions/workflows/ci.yml)

Zero-dependency Python helper for small, verifiable, reproducible experiments.

You do **not** install it. You just copy one file into your project and start using it.

## Why this exists

Every time you start a tiny controlled experiment, you end up rewriting the same three pieces of code:

1.  Fix all random seeds so the run can be reproduced later.
2.  Append rows to a CSV file without duplicating header logic.
3.  Group results and compute basic stats like mean / std by treatment group.

For small personal experiments, pulling in pandas or other heavy dependencies is unnecessary friction. This kit stays under 120 lines of pure standard library Python.

## Usage

Copy `tiny_experiment_kit.py` into your project folder. Then:

```python
from tiny_experiment_kit import seed_all, append_csv, read_csv, summarize_groups

# Make the entire run deterministic
seed_all(42)

# Log one result row to CSV, auto-creating parent directories and headers
append_csv("results/run-01.csv", {
    "seed": 42,
    "treatment": "baseline",
    "trial": 3,
    "score": 0.872,
})

# Read back later and aggregate by group
rows = read_csv("results/run-01.csv")
summary = summarize_groups(rows, group_key="treatment", value_key="score")
print(summary)
```

## Run the example

```bash
cd tiny-experiment-kit
python3 example_plant_growth.py
```

Expected output (seed 42, fully deterministic):

```
Results written to .../plant_results.csv

Group summary:
{'count': 6, 'mean': 11.013167, 'std': 0.207494, 'min': 10.737, 'max': 11.332, 'sum': 66.079, 'group': 'control'}
{'count': 6, 'mean': 12.383667, 'std': 0.199801, 'min': 12.063, 'max': 12.604, 'sum': 74.302, 'group': 'treatment'}
```


## Testing

```bash
python3 -m pytest test_tiny_experiment_kit.py -v
```

All 14 tests should pass on Python 3.10–3.13 with zero additional dependencies.

## License

MIT
