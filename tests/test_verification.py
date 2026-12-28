"""Verification catalogue independent reference and error reporting tests."""
import json
import subprocess
import sys
import os
from pathlib import Path
import pytest
from mechfem.verification import list_cases, evaluate_case, run_suite, assess
from mechfem.verification_cases import CASES
from mechfem._bridge import Engine, OFFLINE_ACTIONS

@pytest.mark.parametrize("case", CASES, ids=lambda c:c["id"])
def test_reference_cases(case):
    actual = evaluate_case(case["id"])
    assert len(actual["rows"]) == len(case["metrics"])
    for row, metric in zip(actual["rows"],case["metrics"]):
        assert row["status"] == ("pass" if metric["python"] else "unsupported"),row
        assert row["reference"] == metric["ref"]
        if metric["python"]:
            assert row["absoluteError"] <= row["limit"]
            assert row["relativeError"] is None if metric["ref"]==0 else row["relativeError"]>=0

def test_failure_cannot_be_passed():
    metric={"ref":10,"atol":.01,"rtol":.001}
    assert assess(metric,10.03)["status"]=="fail"
    assert assess(metric,10.01)["status"]=="pass"
    assert assess(metric,float("nan"))["status"]=="error"
    assert assess(metric,None)["status"]=="unsupported"
    zero=dict(metric,ref=0)
    assert assess(zero,.02)["status"]=="fail"
    assert assess(zero,0)["relativeError"] is None

def test_catalogue_is_immutable_to_callers():
    cb=list_cases()
    cb[0]["metrics"][0]["ref"]=999
    assert list_cases()[0]["metrics"][0]["ref"]!=999
    with pytest.raises(ValueError):evaluate_case("unknown")
    with pytest.raises(ValueError):run_suite("unknown")

def test_live_bridge_not_cached_or_parameterized(monkeypatch):
    engine=Engine()
    req=json.dumps({"action":"verification","case":"cantilever-tip"})
    assert "verification" in OFFLINE_ACTIONS
    assert json.loads(engine.respond(req))["rows"][0]["status"]=="pass"
    assert not engine.cache
    assert json.loads(engine.respond('{"action":"verification","case":"cantilever-tip","model":{}}'))["error"]=="invalid"
    assert json.loads(engine.respond('{"action":"verification","case":"unknown"}'))["error"]=="invalid"
    import mechfem.verification as v
    def fail(_):raise ValueError("solver failure")
    monkeypatch.setattr(v,"solve_project",fail)
    rows=json.loads(engine.respond(req))["rows"]
    assert rows[0]["status"]=="error" and rows[-1]["status"]=="unsupported"

def test_cli_suite():
    p=subprocess.run([sys.executable,"-m","mechfem","verify"],capture_output=True,text=True,env={**os.environ,"PYTHONPATH":str(Path(__file__).resolve().parents[1]/"src")})
    assert p.returncode==0,p.stderr
    assert json.loads(p.stdout)["counts"]==run_suite()["counts"]


def test_native_host_adapters_verify_same_case():
    import importlib.util
    root=Path(__file__).resolve().parents[1]
    req=json.dumps({"action":"verification","case":"cantilever-tip"})
    for key, path in (("vcwin",root/"windows/engine.py"),("vcand",root/"android/app/src/main/python/mobile_engine.py")):
        spec=importlib.util.spec_from_file_location(key,path)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        value=module.Engine().respond(req) if key=="vcwin" else module.respond(req)
        assert json.loads(value)==evaluate_case("cantilever-tip")
