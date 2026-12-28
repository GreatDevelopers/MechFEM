import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import pytest

from mechfem.project import load_project, solve_project, validate_project

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = ROOT / "examples" / "projects"


def test_analytic_point_load():
    result = solve_project(load_project(PROJECTS / "simply-supported-point-load.mfem"))
    expected = -10000 * 6**3 / (48 * 200e9 * 8000e-8)
    assert result["displacements"][1][1] == pytest.approx(expected)
    assert np.asarray(result["reactions"])[[0,2],1] == pytest.approx([5000,5000])


def test_analytic_cantilever():
    result = solve_project(load_project(PROJECTS / "cantilever-tip-load.mfem"))
    expected = -5000 * 4**3 / (3 * 200e9 * 8000e-8)
    assert result["displacements"][1][1] == pytest.approx(expected)
    assert result["reactions"][0] == pytest.approx([0,5000,20000])


def test_analytic_triangular_load():
    model = {"kind":"beam", "nodes":[[0,0,3,0,0,0],[10,0,0,0,0,0]],
             "edges":[[0,1,0,2]],"section":[200,100,10000,173.205]}
    result = solve_project(model)
    assert result["reactions"][0] == pytest.approx([0,10000,66666.6666667])
    assert result["displacements"][1][1] == pytest.approx(-11*2000*10**4/(120*200e9*1e-4))


@pytest.mark.parametrize("path", sorted(PROJECTS.glob("*.mfem")))
def test_all_samples_are_solvable(path):
    out = solve_project(load_project(path))
    assert np.isfinite(out["displacements"]).all()
    assert np.isfinite(out["reactions"]).all()
    assert json.dumps(out, allow_nan=False)


def test_javascript_parity():
    import shutil
    if not shutil.which("node"):
        pytest.skip("Node.js not installed")
    results = json.loads(subprocess.check_output(["node", str(ROOT/"tests/solver-parity.cjs")], cwd=ROOT, timeout=30))
    for case in results:
        out = solve_project(case["model"])
        n = len(out["displacementComponents"])
        np.testing.assert_allclose(out["displacements"],np.array(case["u"]).reshape(-1,3)[:,:n],rtol=1e-7,atol=1e-10)
        np.testing.assert_allclose(out["reactions"],1000*np.array(case["R"]).reshape(-1,3)[:,:n],rtol=1e-7,atol=1e-5)
        np.testing.assert_allclose(out["memberAxialForces_N"],1000*np.array(case["axial"]),rtol=1e-7,atol=1e-5)


@pytest.mark.parametrize("updates", [{"schemaVersion":2},{"schemaVersion":True},{"kind":"frame3"},{"section":[True,50,8000,100]},{"section":[float("nan"),50,8000,100]},{"edges":[[0,1,False,0]]},{"unknown":1},{"nodes":[[0,0,0,0,0,0],[1,0,0,0,0,0]]}])
def test_unsupported_schema_rejected(updates):
    model = load_project(PROJECTS / "cantilever-tip-load.mfem")
    model.update(updates)
    with pytest.raises(ValueError):
        validate_project(model)


def test_mechanism_rejected():
    model = {"kind":"truss","nodes":[[0,0,1,0,0,0],[1,0,0,0,-1,0]],"edges":[[0,1,0,0]],"section":[200,50,8000,100]}
    validate_project(model)
    with pytest.raises(ValueError):
        solve_project(model)


def test_duplicate_keys_rejected(tmp_path):
    p = tmp_path / "duplicate.mfem"
    p.write_text('{"kind":"beam","kind":"truss"}')
    with pytest.raises(ValueError,match="Duplicate JSON key"):
        load_project(p)


def test_file_size_limit(tmp_path):
    p = tmp_path / "large.mfem"
    p.write_bytes(b" "*2_000_001)
    with pytest.raises(ValueError,match="2 MB"):
        load_project(p)


@pytest.mark.parametrize("action", ["validate", "solve"])
def test_cli_subprocess(action):
    proc=subprocess.run([sys.executable,"-m","mechfem",action,str(PROJECTS/"cantilever-tip-load.mfem")],capture_output=True,text=True,cwd=ROOT,env={**__import__('os').environ,"PYTHONPATH":str(ROOT/"src")})
    assert proc.returncode==0,proc.stderr
    assert json.loads(proc.stdout)["kind"]=="beam"


def test_cli_missing_path():
    proc=subprocess.run([sys.executable,"-m","mechfem","solve","missing.mfem"],capture_output=True,text=True,cwd=ROOT,env={**__import__('os').environ,"PYTHONPATH":str(ROOT/"src")})
    assert proc.returncode==2 and proc.stdout=="" and "MechFEM:" in proc.stderr
