"""Loopback HTTP boundary and full shared-engine parity."""
from http.client import HTTPConnection
import importlib.util
import json
from pathlib import Path
import threading
import pytest
from test_shared_build import bridge_requests
from mechfem._bridge import Engine

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("linux_host", ROOT/"linux/launch.py")
linux = importlib.util.module_from_spec(spec)
spec.loader.exec_module(linux)

@pytest.fixture(scope="module")
def host(tmp_path_factory):
    ui = tmp_path_factory.mktemp("linux-ui")
    linux.compose(ui)
    with linux.LocalServer(0, ui) as server:
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        try:
            yield server
        finally:
            server.shutdown()
            thread.join()

def http(host, method, path, body=None, headers=None):
    connection = HTTPConnection("127.0.0.1", host.server_port, timeout=30)
    try:
        connection.request(method, path, body=body, headers=headers or {})
        response = connection.getresponse()
        return response.status, response.read(), dict(response.getheaders())
    finally:
        connection.close()

def authorized(host):
    return {"Origin": host.origin, "X-MechFEM-Token": host.token,
            "Content-Type": "application/json"}

def test_static_private_assets(host):
    assert host.server_address[0] == "127.0.0.1"
    status, page, headers = http(host, "GET", "/studio.html")
    assert status == 200 and host.token.encode() not in page
    assert b"manifest.webmanifest" in page
    assert http(host,"GET","/api/session")[0] == 403
    status, data, headers = http(host,"GET","/api/session",headers={"X-MechFEM-Session":"1"})
    assert status==200 and json.loads(data)["token"]==host.token and headers["Cache-Control"]=="no-store"
    assert headers["Cache-Control"] == "no-store"
    assert headers["Cross-Origin-Resource-Policy"] == "same-origin"
    assert "connect-src 'self'" in headers["Content-Security-Policy"]
    assert http(host, "GET", "/linux-bridge.js")[0] == 200
    assert http(host, "GET", "/../src/mechfem/_bridge.py")[0] == 404
    assert http(host, "GET", "/studio.html", headers={"Host": "untrusted.test"})[0] == 403
    assert http(host, "GET", "/english.html", headers={"Sec-Fetch-Site":"cross-site"})[0] == 403

@pytest.mark.parametrize("data", bridge_requests(), ids=lambda r:r["action"])
def test_http_engine_parity(host, data):
    raw = json.dumps(data)
    status, body, _ = http(host, "POST", "/api/solve", raw, authorized(host))
    assert status == 200
    result = json.loads(body)
    assert "error" not in result
    assert result == json.loads(Engine().respond(raw))

@pytest.mark.parametrize("action", ["vision","ocr","shell_command","read_file"])
def test_forbidden_actions(host, action):
    assert http(host, "POST", "/api/solve", json.dumps({"action":action}), authorized(host))[0] == 400

def test_csrf_and_invalid_input(host):
    assert http(host,"POST","/api/solve","{}",{"Content-Type":"application/json"})[0] == 403
    headers = authorized(host)
    assert http(host,"POST","/api/solve","{}",{**headers,"X-MechFEM-Token":"wrong"})[0] == 403
    assert http(host,"POST","/api/solve","{}",{**headers,"Origin":"http://evil.test"})[0] == 403
    assert http(host,"POST","/api/solve","{}",{**headers,"Host":"evil.test"})[0] == 403
    assert http(host,"POST","/api/solve","{}",{**headers,"Content-Type":"text/plain"})[0] == 415
    assert http(host,"POST","/api/solve","[]",headers)[0] == 400
    assert http(host,"POST","/api/solve","not json",headers)[0] == 400
    assert http(host,"POST","/api/solve","{}",{**headers,"Content-Length":str(linux.MAX_BODY+1)})[0] == 413
    assert http(host,"POST","/api/solve","{}",{**headers,"Transfer-Encoding":"chunked"})[0] == 415
    assert http(host,"POST","/file","{}",headers)[0] == 404

def test_pwa_shell_and_local_api(host):
    status, body, headers = http(host,"GET","/manifest.webmanifest")
    assert status == 200 and json.loads(body)["display"] == "standalone"
    for size in (192,512):
        status, data, headers=http(host,"GET",f"/mechfem-{size}.png")
        assert status==200 and data.startswith(b"\x89PNG") and headers["Content-Type"]=="image/png"
    status, body, _=http(host,"GET","/service-worker.js")
    assert status==200 and b"__PRECACHE_ASSETS__" not in body and host.token.encode() not in body
    project={"kind":"beam","nodes":[[0,0,3,0,0,0],[4,0,0,0,-5,0]],"edges":[[0,1,0,0]],"section":[200,50,8000,100]}
    raw=json.dumps(project)
    assert http(host,"POST","/api/project/validate",raw)[0]==403
    assert http(host,"POST","/api/project/validate",raw,authorized(host))[0]==200
    status, data, _=http(host,"POST","/api/project/solve",raw,authorized(host))
    assert status==200 and json.loads(data)["reactions"][0][1] == pytest.approx(5000)
    assert http(host,"POST","/api/project/solve","{}",authorized(host))[0]==400
    assert http(host,"POST","/api/project/solve",raw,{**authorized(host),"Content-Length":str(linux.MAX_FILE_BYTES+1)})[0]==413
    assert http(host,"GET","/api/session",headers={"X-MechFEM-Session":"1","Sec-Fetch-Site":"cross-site"})[0]==403
    unstable={"kind":"truss","nodes":[[0,0,1,0,0,0],[1,0,0,0,-1,0]],"edges":[[0,1,0,0]],"section":[200,50,8000,100]}
    assert http(host,"POST","/api/project/validate",json.dumps(unstable),authorized(host))[0]==200
    assert http(host,"POST","/api/project/solve",json.dumps(unstable),authorized(host))[0]==422

def test_pwa_composition_deterministic(tmp_path):
    a=tmp_path/"a";b=tmp_path/"b"
    a.mkdir();b.mkdir();linux.compose(a);linux.compose(b)
    assert (a/"service-worker.js").read_bytes()==(b/"service-worker.js").read_bytes()
    assert {p.name:p.read_bytes() for p in a.iterdir()}=={p.name:p.read_bytes() for p in b.iterdir()}


def test_portable_ui_integrity(tmp_path):
    import hashlib
    ui=tmp_path/"ui";ui.mkdir()
    (ui/"studio.html").write_bytes(b"demo")
    manifest=tmp_path/"ui-integrity.json"
    manifest.write_text(json.dumps({"studio.html":hashlib.sha256(b"demo").hexdigest()}))
    assert linux.verified_ui(ui,manifest)==ui
    (ui/"studio.html").write_bytes(b"modified")
    with pytest.raises(ValueError,match="integrity check failed"):
        linux.verified_ui(ui,manifest)
    (ui/"studio.html").write_bytes(b"demo")
    (ui/"extra.html").write_bytes(b"unexpected")
    with pytest.raises(ValueError,match="integrity check failed"):
        linux.verified_ui(ui,manifest)

def test_linux_cli_dispatch(capsys):
    assert linux.main(["--cli","verify","--case","cantilever-tip"])==0
    assert json.loads(capsys.readouterr().out)["counts"]["pass"]==3


def test_versioned_analysis_endpoint(host):
    req={"apiVersion":1,"action":"mesh_line","length":2,"nx":2}
    raw=json.dumps(req);headers=authorized(host)
    assert http(host,"POST","/api/analysis",raw)[0]==403
    status,body,_=http(host,"POST","/api/analysis",raw,headers)
    assert status==200 and json.loads(body)['result']['nodes']==[[0.0],[1.0],[2.0]]
    assert http(host,"POST","/api/analysis",json.dumps({"apiVersion":1,"action":"vision"}),headers)[0]==422
    assert http(host,"POST","/api/analysis",'{"apiVersion":1,"action":"mesh_line","action":"vision"}',headers)[0]==400
    token=json.loads(http(host,"GET","/api/session",headers={"X-MechFEM-Session":"1"})[1])
    assert token['analysisEndpoint']=='/api/analysis' and len(token['analysisCapabilities']['actions'])==23
