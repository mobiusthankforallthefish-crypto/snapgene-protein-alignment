"""Run with python -m unittest -v."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from align import analyze, read_fasta, validate


class PairTests(unittest.TestCase):
    def test_denominators_and_position(self):
        s = analyze(("AIL-K", "AV-PR"), [3, 4])
        self.assertEqual((s["identical"], s["positive"], s["gaps"]), (1, 3, 2))
        self.assertEqual(s["identity"], 1/5)
        self.assertEqual(s["ungapped_identity"], 1/3)
        self.assertEqual(s["sites"]["L3"], {"column": 3, "B": None})
        self.assertEqual(s["sites"]["K4"], {"column": 5, "B": "R4"})

    def test_reject_changes(self):
        for pair in [("MM", "VT"), ("ME-", "VT-"), ("ME", "V")]:
            with self.assertRaises(ValueError):
                validate(pair, ("ME", "VT"))

    def test_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp)/"test.fa"
            for text in [">a\nMX", ">a\nMA\n>b\nMN", ">a\n", "MA", ">dna\nACGT"]:
                f.write_text(text, encoding="utf-8")
                with self.assertRaises(ValueError):
                    read_fasta(f)

    def test_demo(self):
        root = Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/"results"
            cmd = [sys.executable, str(root/"align.py"), str(root/"demo-a.fasta"),
                   str(root/"demo-b.fasta"), "--out", str(out), "--shuffle", "19"]
            subprocess.run(cmd, capture_output=True, check=True)
            meta = json.loads((out/"results.json").read_text(encoding="utf-8"))
            self.assertEqual(meta["stats"]["Biopython global"]["gaps"], 1)
            self.assertEqual(meta["permutation"]["repeats"], 19)
            self.assertTrue((out/"report.pdf").read_bytes().startswith(b"%PDF"))
            self.assertTrue((out/"global.aln").is_file())
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
