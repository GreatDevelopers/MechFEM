import json,sys,subprocess,os
from pathlib import Path
from copy import deepcopy
import numpy as np
import pytest
from mechfem.analysis import run_analysis, describe_api, validate_model, load_request
from mechfem import write_dxf
from test_shared_build import bridge_requests

ROOT=Path(__file__).resolve().parents[1]
BEAM=dict(kind='beam',nodes=[[0,0,3,0,0,0],[2,0,0,0,-10,0]],edges=[[0,1,0,0]],section=[200,100,8000,100])
SPACE=dict(kind='frame3',nodes=[[0]*9,[4,0,0,2,-3,-12,1,0,0]],edges=[[0,1]],fixed=[[1]*6,[0]*6],section=[200,50,8000,6000,77,9000])


def run(action,**kw):return run_analysis(dict(apiVersion=1,action=action,**kw))['result']


def test_static_spatial_and_planar():
    p=run('static',model=BEAM);assert p['displacements'][1][1]==pytest.approx(-10000*2**3/(3*200e9*8e-5))
    r=run('static',model=SPACE);assert r['u'][1][2]==pytest.approx(-.016)


@pytest.mark.parametrize('req',bridge_requests(),ids=lambda r:r['action'])
def test_bridge_analysis_actions(req):
    req=deepcopy(req); action=req.pop('action')
    spec=describe_api()['actions'][action]; allowed=set(spec['required']+spec['optional']); req={k:v for k,v in req.items() if k in allowed}
    result=run(action,**req); assert isinstance(result,dict);json.dumps(result,allow_nan=False)


def test_mesh_influence_fatigue_and_combination():
    assert len(run('mesh_line',length=3,nx=3)['elements'])==3
    assert len(run('mesh_rectangle',a=2,b=1,nx=3,ny=2)['elements'])==6
    assert len(run('mesh_cylinder',radius=1,length=1,ncirc=8,nz=2)['elements'])==16
    assert len(run('mesh_folded',panel_length=1,width=1,angle_degrees=45,nx=2,ny=3)['elements'])==12
    assert run('influence',span=4,section=2,positions=[2])['moment']==[1.]
    assert run('moving_load_response',span=4,section=2,leading_positions=[2],axle_loads=[100],axle_offsets=[0])['moment']==[100.]
    assert run('moving_load_envelope',span=4,section=2,axle_loads=[100],axle_offsets=[0])['moment']['maximum']==100.
    f=run('fatigue',sn_cycles=[1e3,1e6],sn_amplitude=[100,10],stress_amplitudes=[0,100],counts=[10,1]);assert f['life_cycles']==[None,1000.]
    c=run('load_combinations',stiffness=[[2.,0.],[0.,3.]],load_cases=[[4.,6.]],coefficients=[[1.]],fixed_dofs=[0]);np.testing.assert_allclose(c['displacements'],[[0.,2.]])


@pytest.mark.parametrize('bad_request',[{'apiVersion':True,'action':'static','model':BEAM},{'apiVersion':1,'action':'vision'}, {'apiVersion':1,'action':'static','model':BEAM,'path':'/tmp/private'}, {'apiVersion':1,'action':'modal','model':BEAM,'rho':True},{'apiVersion':1,'action':'mesh_line','length':float('nan'),'nx':2},{'apiVersion':1,'action':'mesh_line','length':1,'nx':True},{'apiVersion':1,'action':'dxf_write','nodes':[[0,0],[1,1]],'elements':[[False,1]]},{'apiVersion':1,'action':'static','model':dict(SPACE,fixed=[[True]*6,[0]*6])},{'apiVersion':1,'action':'static','model':dict(SPACE,edges=[[0,0]])},{'apiVersion':1,'action':'static','model':dict(SPACE,unknown=1)}])
def test_strict_input(bad_request):
    with pytest.raises(ValueError):run_analysis(bad_request)


def test_cli_and_duplicate_key(tmp_path):
    path=tmp_path/'request.json';path.write_text(json.dumps({'apiVersion':1,'action':'static','model':BEAM}))
    proc=subprocess.run([sys.executable,'-m','mechfem','analyze',str(path)],cwd=ROOT,env={**os.environ,'PYTHONPATH':str(ROOT/'src')},capture_output=True,text=True)
    assert proc.returncode==0,proc.stderr;assert json.loads(proc.stdout)['action']=='static'
    path.write_text('{"apiVersion":1,"action":"static","action":"vision"}')
    with pytest.raises(ValueError,match='Duplicate'):load_request(path)


def test_catalogue_complete_and_independent():
    a=describe_api();a['actions'].clear();assert len(describe_api()['actions'])==23


def test_verification_and_dxf_read():
    report=run('verification',case='cantilever-tip');assert report['counts']['pass']==3 and report['counts']['unsupported']==1
    r=run('dxf_read',text=write_dxf([[0,0],[1,1]],[[0,1]],unit='mm'))
    assert r['nodes']==[[0,0],[1,1]]

def test_headless_mesh_limit():
    with pytest.raises(ValueError,match='10,000'):run('mesh_rectangle',a=1,b=1,nx=200,ny=200)
