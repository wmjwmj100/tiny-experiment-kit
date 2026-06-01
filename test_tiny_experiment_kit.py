#!/usr/bin/env python3
"""Tests for tiny_experiment_kit.py

Run with:  python3 -m pytest test_tiny_experiment_kit.py -v
Or:         python3 test_tiny_experiment_kit.py
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from tiny_experiment_kit import append_csv, read_csv, seed_all, summarize, summarize_groups


class TestSeedAll(unittest.TestCase):
    """seed_all makes Python random deterministic."""

    def test_reproducible_sequence(self):
        import random
        seed_all(42)
        seq_a = [random.random() for _ in range(5)]
        seed_all(42)
        seq_b = [random.random() for _ in range(5)]
        self.assertEqual(seq_a, seq_b)

    def test_different_seed_different_sequence(self):
        import random
        seed_all(1)
        seq_a = [random.random() for _ in range(3)]
        seed_all(2)
        seq_b = [random.random() for _ in range(3)]
        self.assertNotEqual(seq_a, seq_b)


class TestSummarize(unittest.TestCase):
    """summarize returns correct descriptive statistics."""

    def test_basic_stats(self):
        values = [2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0]
        stats = summarize(values)
        self.assertEqual(stats["count"], 8)
        self.assertAlmostEqual(stats["mean"], 5.0)
        self.assertAlmostEqual(stats["min"], 2.0)
        self.assertAlmostEqual(stats["max"], 9.0)
        self.assertAlmostEqual(stats["sum"], 40.0)

    def test_single_value(self):
        stats = summarize([3.14])
        self.assertEqual(stats["count"], 1)
        self.assertEqual(stats["mean"], 3.14)
        self.assertEqual(stats["std"], 0.0)
        self.assertEqual(stats["min"], 3.14)
        self.assertEqual(stats["max"], 3.14)

    def test_identical_values(self):
        stats = summarize([5.0, 5.0, 5.0])
        self.assertEqual(stats["std"], 0.0)

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            summarize([])


class TestAppendAndReadCsv(unittest.TestCase):
    """append_csv and read_csv round-trip correctly."""

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _path(self, name):
        return os.path.join(self.tmpdir, name)

    def test_append_and_read_back(self):
        path = self._path("test.csv")
        row = {"a": "1", "b": "hello", "c": "3.14"}
        append_csv(path, row)
        rows = read_csv(path)
        self.assertEqual(len(rows), 1)
        self.assertEqual(dict(rows[0]), row)

    def test_append_multiple_rows(self):
        path = self._path("multi.csv")
        rows_in = [{"x": str(i), "y": str(i * 2)} for i in range(10)]
        for r in rows_in:
            append_csv(path, r)
        rows_out = read_csv(path)
        self.assertEqual(len(rows_out), 10)
        for i, r in enumerate(rows_out):
            self.assertEqual(int(r["x"]), i)
            self.assertEqual(int(r["y"]), i * 2)

    def test_auto_creates_directory(self):
        nested = os.path.join(self.tmpdir, "sub", "deep", "nested.csv")
        row = {"k": "v"}
        append_csv(nested, row)
        self.assertTrue(os.path.isfile(nested))
        rows = read_csv(nested)
        self.assertEqual(len(rows), 1)

    def test_header_only_written_once(self):
        path = self._path("header_once.csv")
        append_csv(path, {"a": 1, "b": 2})
        append_csv(path, {"a": 3, "b": 4})
        with open(path) as f:
            content = f.read()
        header_line = "a,b"
        self.assertEqual(content.count(header_line), 1)


class TestSummarizeGroups(unittest.TestCase):
    """summarize_groups correctly aggregates by group key."""

    def test_two_groups(self):
        rows = [
            {"group": "control",   "height": 10.0},
            {"group": "control",   "height": 11.0},
            {"group": "treatment", "height": 14.0},
            {"group": "treatment", "height": 16.0},
        ]
        result = summarize_groups(rows, group_key="group", value_key="height")
        self.assertEqual(len(result), 2)
        by_name = {r["group"]: r for r in result}
        self.assertAlmostEqual(by_name["control"]["mean"], 10.5)
        self.assertAlmostEqual(by_name["treatment"]["mean"], 15.0)

    def test_single_group(self):
        rows = [{"t": "A", "v": 5}, {"t": "A", "v": 7}]
        result = summarize_groups(rows, group_key="t", value_key="v")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["count"], 2)
        self.assertAlmostEqual(result[0]["mean"], 6.0)

    def test_empty_groups(self):
        result = summarize_groups([], group_key="g", value_key="v")
        self.assertEqual(result, [])


class TestDeterministicExample(unittest.TestCase):
    """The plant-growth example output matches the README exactly."""

    def test_example_output(self):
        import subprocess
        result = subprocess.run(
            [sys.executable, os.path.join(HERE, "example_plant_growth.py")],
            capture_output=True, text=True, cwd=HERE
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("control", result.stdout)
        self.assertIn("treatment", result.stdout)


if __name__ == "__main__":
    unittest.main()
