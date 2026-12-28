"""Versioned headless analysis API shared by CLI and optional local clients.

This facade reuses existing numerical functions and bridge adapters. It is not
a second FEM solver. Strict request envelopes reject unknown keys, non-finite
numbers, unsupported geometry and oversized inputs before calculation.
"""
from copy import deepcopy
import json
from pathlib import Path
import math
import numpy as np

from .project import validate_project, solve_project, _unique_object, MAX_FILE_BYTES
from ._bridge import calculate
from .mesh import line_mesh, rectangular_mesh, cylindrical_surface_mesh, folded_surface_mesh
from .verification import run_suite
from .influence import beam_influence, moving_load_response, moving_load_envelope
from .fatigue import fatigue_damage
from .load_cases import solve_load_combinations

API_VERSION = 1
MAX_VECTOR = 10_000
MAX_RESPONSE_BYTES = 4_000_000
# Input/result unit conventions are explicit so callers cannot confuse the
# mixed historical .mfem engineering units with the SI Python engine.
_SPECS = {
    'static': ('model', '', 'project units', 'SI nodal displacement/reaction and member axial force; not interpolated extrema'),
    'space': ('model', '', 'spatial project units', 'SI spatial displacements and internal forces'),
    'modal': ('model rho', '', 'project units; rho kg/m³', 'Hz; normalized mode shapes'),
    'space_modal': ('model rho count', '', 'spatial project units; rho kg/m³', 'Hz; normalized mode shapes'),
    'buckle': ('model axial divisions', '', 'project units; axial kN', 'dimensionless load factors; mode shapes and coordinates m'),
    'nonlinear_truss': ('model steps', 'factors yield_stress hardening', 'project units; stress MPa; factors dimensionless', 'SI displacements, reactions, forces, strains'),
    'transient': ('model rho source target amplitude frequency duration damping', '', 'project units; rho kg/m³; amplitude kN; frequency Hz; duration s; damping percent', 'x s; y mm; v m/s; a m/s²'),
    'sweep': ('model rho source target amplitude frequency duration damping', '', 'project units; rho kg/m³; amplitude kN; frequency Hz; duration s; damping percent', 'x Hz; y mm; phase degrees'),
    'plate': ('a b nx ny E nu t q boundary loading', '', 'a,b m; E GPa; t mm; q kPa', 'SI mesh, displacements, forces, resultants'),
    'shell': ('kind a b nx ny E nu t q drill angle', '', 'a,b m; E GPa; t mm; q kPa; angle degrees', 'SI mesh, displacements, forces, resultants'),
    'verification': ('', 'case', 'fixed reference cases; optional case ID', 'per-metric reference units, tolerances and pass/fail/unsupported'),
    'abaqus_write': ('model', 'poisson allow_equivalent', 'project units', 'Abaqus-style SI INP text; explicitly limited subset'),
    'dxf_read': ('text', 'unit ignore_unsupported', 'explicit drawing unit or DXF metadata', 'coordinates m'),
    'dxf_write': ('nodes elements', 'unit', 'nodes m; requested drawing output unit', 'DXF text'),
    'mesh_line': ('length nx', '', 'length m', 'mesh coordinates m; zero-based connectivity'),
    'mesh_rectangle': ('a b nx ny', '', 'a,b m', 'mesh coordinates m; zero-based connectivity'),
    'mesh_cylinder': ('radius length ncirc nz', '', 'radius,length m', 'mesh coordinates m; zero-based connectivity'),
    'mesh_folded': ('panel_length width angle_degrees nx ny', '', 'length,width m; angle degrees', 'mesh coordinates m; zero-based connectivity'),
    'influence': ('span section positions', 'side', 'lengths m', 'unit-force influence: dimensionless reaction/shear, moment m'),
    'moving_load_response': ('span section leading_positions axle_loads axle_offsets', 'side', 'lengths m, axle loads N', 'reactions/shear N, moment N·m'),
    'moving_load_envelope': ('span section axle_loads axle_offsets', '', 'lengths m, axle loads N', 'reactions/shear N, moment N·m, position m'),
    'fatigue': ('sn_cycles sn_amplitude stress_amplitudes counts', 'mean_stresses ultimate_strength', 'consistent stress unit (recommend Pa), cycles', 'equivalent stress same unit; cycles life; damage dimensionless; null means infinite life only'),
    'load_combinations': ('stiffness load_cases coefficients fixed_dofs', '', 'consistent SI stiffness/nodal forces; dimensionless factors', 'SI nodal load/displacement/reaction envelopes'),
}
_MODEL_FIELDS = {'kind','nodes','edges','section','fixed','schemaVersion'}


def describe_api():
    """Return a fresh machine-readable catalogue, without inspecting files."""
    return {'apiVersion':API_VERSION, 'requestEncoding':'UTF-8 JSON',
            'projectUnits': {'planar':'x,y m; Fx,Fy kN; M kN·m; E GPa; A cm²; I cm⁴; section modulus cm³; distributed load kN/m',
                             'spatial':'x,y,z m; force kN; moment kN·m; E,G GPa; A cm²; Iy,Iz,J cm⁴'},
            'actions': {name:{'required':a.split(),'optional':b.split(),'inputUnits':c,'resultScope':d} for name,(a,b,c,d) in _SPECS.items()},
            'limits':{'requestBytes':MAX_FILE_BYTES,'projectNodes':100,'projectElements':300,'matrixDofs':300,'headlessMeshNodes':10_000,'responseBytes':MAX_RESPONSE_BYTES},
            'scope':'Existing supported solvers only; no inferred loads, material, safety certification, network or filesystem writes.'}


def _number(x):
    return type(x) in (int,float) and abs(x) <= 1e15 and math.isfinite(x)


def _integer(x, lo, hi):
    return type(x) is int and lo <= x <= hi


def _vector(x, label, lo=1, hi=MAX_VECTOR, integer=False):
    if not isinstance(x,list) or not lo<=len(x)<=hi or not all((type(v) is int if integer else _number(v)) and abs(v)<=1e15 for v in x):
        raise ValueError(f'Invalid {label}; expected a bounded numeric array.')
    return x


def _matrix(x, label, minrows=1,maxrows=300,mincols=1,maxcols=300):
    if not isinstance(x,list) or not minrows<=len(x)<=maxrows:
        raise ValueError(f'Invalid {label} row count.')
    cols=None
    for row in x:
        _vector(row,label,mincols,maxcols)
        cols=len(row) if cols is None else cols
        if len(row)!=cols:raise ValueError(f'Ragged {label}.')
    return x


def validate_model(model):
    """Validate supported planar or spatial model schema, not stability."""
    if not isinstance(model,dict):raise ValueError('Model must be an object.')
    kind=model.get('kind')
    if kind in ('beam','frame','truss'):
        return validate_project(model)
    if kind not in ('truss3','frame3') or set(model)-_MODEL_FIELDS:
        raise ValueError('Unsupported spatial model fields or type.')
    version=model.get('schemaVersion',1)
    if type(version) not in (int,float) or version!=1:raise ValueError('Unsupported project schema version.')
    nodes=_matrix(model.get('nodes'),'spatial nodes',2,100,9,9)
    edges=_matrix(model.get('edges'),'spatial members',1,300,2,2)
    section=_vector(model.get('section'),'section',6,6)
    if any(v<=0 for v in section):raise ValueError('Section properties must be positive.')
    dof=6 if kind=='frame3' else 3
    fixed=_matrix(model.get('fixed'),'restraints',len(nodes),len(nodes),dof,dof)
    if any(type(x) is not int or x not in (0,1) for row in fixed for x in row) or not any(x for row in fixed for x in row):
        raise ValueError('Spatial restraints must use integer 0 or 1, with at least one support.')
    coords=[tuple(row[:3]) for row in nodes]
    if len(set(coords))!=len(coords):raise ValueError('Duplicate spatial node coordinates.')
    if dof==3 and any(x for row in nodes for x in row[6:]):raise ValueError('Spatial trusses cannot carry nodal moments.')
    seen=set(); used=set()
    for i,j in edges:
        if not (_integer(i,0,len(nodes)-1) and _integer(j,0,len(nodes)-1)) or i==j:
            raise ValueError('Invalid spatial member indices.')
        pair=tuple(sorted((i,j)))
        if pair in seen or math.dist(coords[i],coords[j])<1e-6:raise ValueError('Duplicate or short spatial member.')
        seen.add(pair);used.update(pair)
    if len(used)!=len(nodes):raise ValueError('Every node must belong to a member.')
    return model


def _json_checked(value):
    if isinstance(value,np.ndarray):return _json_checked(value.tolist())
    if isinstance(value,np.generic):return _json_checked(value.item())
    if isinstance(value,dict):return {k:_json_checked(v) for k,v in value.items()}
    if isinstance(value,(list,tuple)):return [_json_checked(v) for v in value]
    if isinstance(value,float) and not math.isfinite(value):raise ValueError('Non-finite calculation result.')
    return value


def _validate_json_tree(v, depth=0):
    if depth>20:raise ValueError('Request nesting limit exceeded.')
    if v is None or type(v) in (bool,str):return
    if type(v) in (int,float):
        if not _number(v):raise ValueError('Invalid or excessively large numeric value.')
        return
    if isinstance(v,list):
        if len(v)>MAX_VECTOR:raise ValueError('Request array limit exceeded.')
        for item in v:_validate_json_tree(item,depth+1)
        return
    if isinstance(v,dict):
        if len(v)>100 or any(type(k) is not str for k in v):raise ValueError('Invalid request object.')
        for item in v.values():_validate_json_tree(item,depth+1)
        return
    raise ValueError('Only JSON data types are accepted.')


def load_request(path):
    """Read a bounded UTF-8 request and reject duplicate JSON keys."""
    with Path(path).open('rb') as f:raw=f.read(MAX_FILE_BYTES+1)
    if len(raw)>MAX_FILE_BYTES:raise ValueError('Request exceeds 2 MB.')
    return json.loads(raw.decode('utf-8-sig'),object_pairs_hook=_unique_object)


def run_analysis(request):
    """Validate a v1 request, call existing numerical code, return strict JSON."""
    _validate_json_tree(request)
    if not isinstance(request,dict) or not _integer(request.get('apiVersion'),1,1):
        raise ValueError('Required apiVersion: 1.')
    if len(json.dumps(request,allow_nan=False).encode())>MAX_FILE_BYTES:raise ValueError('Request exceeds 2 MB.')
    action=request.get('action')
    if not isinstance(action,str) or action not in _SPECS:raise ValueError('Unsupported analysis action.')
    required,optional,*_=_SPECS[action]; required=set(required.split());optional=set(optional.split())
    fields=set(request)-{'apiVersion','action'}
    if not required<=fields or fields-(required|optional):raise ValueError('Missing or unknown fields for '+action+'.')
    r={k:v for k,v in request.items() if k!='apiVersion'}
    if 'model' in r:
        validate_model(r['model']);kind=r['model']['kind']
        if action in ('space','space_modal') and kind not in ('truss3','frame3'):raise ValueError('Spatial action requires a spatial model.')
        if action in ('modal','buckle','nonlinear_truss','transient','sweep') and kind not in ('beam','truss','frame'):raise ValueError('Planar action requires a planar model.')
        if action=='nonlinear_truss' and kind!='truss':raise ValueError('Nonlinear truss action requires planar truss geometry.')
    # Strict scalar and boolean types before the older adapter's conversions.
    for key in ('rho','a','b','E','nu','t','q','drill','angle','amplitude','frequency','duration','damping','hardening','poisson','length','radius','panel_length','width','angle_degrees','span','section','ultimate_strength'):
        if key in r and not (key=='ultimate_strength' and r[key] is None) and not _number(r[key]):raise ValueError('Invalid numeric field: '+key)
    for key in ('allow_equivalent','ignore_unsupported'):
        if key in r and type(r[key]) is not bool:raise ValueError('Expected boolean '+key)
    for key in ('count','steps','divisions','nx','ny','ncirc','nz'):
        if key in r and not _integer(r[key],1,100_000):raise ValueError('Expected positive integer '+key)
    for key in ('source','target'):
        if key in r:_vector(r[key],key,2,2,integer=True)
    for key in ('axial','factors','positions','leading_positions','axle_loads','axle_offsets','sn_cycles','sn_amplitude','stress_amplitudes','counts','mean_stresses'):
        if key in r and r[key] is not None:_vector(r[key],key)
    if action=='dxf_write':
        _matrix(r['nodes'],'DXF nodes',2,100,2,2)
        _matrix(r['elements'],'DXF members',1,300,2,2)
        if any(type(x) is not int for row in r['elements'] for x in row):raise ValueError('DXF member indices must be integers.')
    if 'yield_stress' in r and r['yield_stress'] is not None and not _number(r['yield_stress']):raise ValueError('Invalid yield stress.')
    if action=='static':
        result=solve_project(r['model']) if r['model']['kind'] in ('beam','frame','truss') else calculate({'action':'space','model':r['model']})
    elif action=='verification':
        result=run_suite(r.get('case'))
    elif action.startswith('mesh_'):
        f={'mesh_line':line_mesh,'mesh_rectangle':rectangular_mesh,'mesh_cylinder':cylindrical_surface_mesh,'mesh_folded':folded_surface_mesh}[action]
        n={'mesh_line':lambda:r['nx']+1,'mesh_rectangle':lambda:(r['nx']+1)*(r['ny']+1),'mesh_cylinder':lambda:r['ncirc']*(r['nz']+1),'mesh_folded':lambda:(2*r['nx']+1)*(r['ny']+1)}[action]()
        if n>10000:raise ValueError('Headless mesh is limited to 10,000 nodes.')
        result=f(**{k:r[k] for k in required}).as_dict()
    elif action=='influence':
        result=beam_influence(r['span'],r['section'],r['positions'],side=r.get('side','after'))
    elif action=='moving_load_response':
        if len(r['axle_loads'])>100 or len(r['leading_positions'])>2000:raise ValueError('Moving-load request too large.')
        result=moving_load_response(r['span'],r['section'],r['leading_positions'],r['axle_loads'],r['axle_offsets'],side=r.get('side','at'))
    elif action=='moving_load_envelope':
        if len(r['axle_loads'])>100:raise ValueError('Too many axles.')
        result=moving_load_envelope(r['span'],r['section'],r['axle_loads'],r['axle_offsets'])
    elif action=='fatigue':
        result=fatigue_damage(r['sn_cycles'],r['sn_amplitude'],r['stress_amplitudes'],r['counts'],mean_stresses=r.get('mean_stresses'),ultimate_strength=r.get('ultimate_strength'))
        result['life_cycles']=[None if np.isposinf(v) else float(v) for v in result['life_cycles']]
        if np.isposinf(result['spectrum_repeats_to_unity']):result['spectrum_repeats_to_unity']=None
    elif action=='load_combinations':
        for key in ('stiffness','load_cases','coefficients'):_matrix(r[key],key)
        _vector(r['fixed_dofs'],'fixed_dofs',0,300,integer=True)
        result=solve_load_combinations(r['stiffness'],r['load_cases'],r['coefficients'],r['fixed_dofs'])
    else:
        result=calculate(r)
    out={'apiVersion':API_VERSION,'action':action,'resultScope':_SPECS[action][3],'result':_json_checked(result)}
    if len(json.dumps(out,allow_nan=False).encode())>MAX_RESPONSE_BYTES:raise ValueError('Analysis result exceeds 4 MB interface limit.')
    return out
