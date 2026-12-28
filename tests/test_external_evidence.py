"""Recalculate the archived independent-solver comparisons without depending on external installations.

The evidence is actual CalculiX 2.20 output. This regression does not
re-execute CalculiX; separate commands and source decks are documented.
"""
import json
import sys
from pathlib import Path
from pytest import approx

ROOT=Path(__file__).resolve().parents[1]
BENCH=ROOT/'benchmarks'/'external'
sys.path.insert(0,str(BENCH))
from compare import compare

def test_archived_independent_reference():
    result=compare(BENCH/'evidence')
    stored=json.loads((BENCH/'evidence'/'comparison.json').read_text())
    assert result['triangle']['max_abs_displacement_difference_m'] < 2e-10
    assert result['solid_beam']['finest_relative_difference'] == approx(stored['solid_beam']['finest_relative_difference'])
    assert result['solid_beam']['finest_relative_difference'] < .01
