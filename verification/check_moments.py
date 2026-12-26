"""Bind the seven Lean inputs to the external OSF file using exact decimal arithmetic."""
import csv
from fractions import Fraction
from hashlib import sha256
from io import StringIO
import os
from pathlib import Path
import re

if not __debug__:
    raise RuntimeError("Enable assertions.")
expected = "12e5319b4c31b07854dcf3688103b7fcffd8bac5cf0a1234049d2900f2adff3e"
data = Path(os.environ["BERG_CSV"]).read_bytes()
assert sha256(data).hexdigest() == expected, "OSF version differs"
rows = {}
for row in csv.DictReader(StringIO(data.decode("utf-8-sig"))):
    k = (int(row["PARTICIPANT"]), int(row["CONDITION"]))
    assert k not in rows
    rows[k] = row
assert set(rows) == {(p, c) for p in range(1, 13) for c in range(1, 7)}

definitions = {
    "srt": ("SRT", 1),
    "bkb": ("BKBSIN", 10),
    "vowels": ("VOWELS", 100),
    "consonants": ("CONS", 100),
    "easyQSMD": ("QSMD", 100),
    "quality": ("SOUNDQUALITY", 1),
    "difficulty": ("DIFFICULTY", 1),
}
code = Path("formal/Audit.lean").read_text(encoding="utf-8")
assert len(re.findall(r"^def \w+ : ℝ := pearson11 ", code, flags=re.M)) == len(definitions)
for name, (column, factor) in definitions.items():
    terms = []
    for p in range(1, 12):
        # Same participants in each condition, ordered as in the procedures.
        b, a, g = (Fraction(rows[p, c][column]) for c in (1, 5, 6))
        x, y = factor * (b - a), factor * (g - b)
        assert x.denominator == y.denominator == 1
        terms.append((x, y, x*x, y*y, x*y))
    args = [str(sum(xs)) for xs in zip(*terms)]
    literals = " ".join("(" + i + ")" if i.startswith("-") else i for i in args)
    line = f"def {name} : ℝ := pearson11 {literals}"
    assert code.splitlines().count(line) == 1, f"Exact sums differ for {column}"
print("All 35 integer sums in the seven Lean definitions agree with the pinned OSF file.")
