"""Reproduce transparent comparisons from CalculiX 2.20 text results.
Pass a folder containing actual triangle.dat and beam{10,20,40}.dat outputs.
Uses the native MechFEM core separately; external inputs are independent.
"""
import argparse,json
from pathlib import Path
import numpy as np
from mechfem import solve_beam, solve_truss
from solid_beam import generate

def read_dat(path):
    data=[{},{}]
    i=-1
    for line in path.read_text().splitlines():
        if line.startswith(" displacements"): i=0
        elif line.startswith(" forces"): i=1
        elif i>=0:
            s=line.split()
            if len(s)==4 and s[0].isdigit():
                data[i][int(s[0])]=[float(v) for v in s[1:]]
    if not all(data):raise ValueError(f"No displacement or force output in {path}")
    return data

def compare(folder):
    pu,pr=solve_truss([[0,0],[2,0],[1,1]],[[0,1],[0,2],[1,2]],200e9,1e-4,[0,0,0,0,0,-10000],[0,1,3])
    cu,cr=read_dat(folder/'triangle.dat')
    u=np.array([cu[i][:2] for i in [1,2,3]]).ravel()
    tri={'mechfem_u_m':pu.tolist(),'calculix_u_m':u.tolist(),
         'max_abs_displacement_difference_m':float(np.max(np.abs(pu-u))),
         'mechfem_support_Fy_N':[float(pr[1]),float(pr[3])],
         'calculix_support_Fy_N':[cr[1][1],cr[2][1]]}
    assert np.allclose(pu,u,rtol=1e-6,atol=1e-12)
    assert np.allclose(tri['mechfem_support_Fy_N'],tri['calculix_support_Fy_N'],atol=1e-4,rtol=0)
    bu,br=solve_beam([0,.1],[(0,1)],210e9,.01*.01**3/12,[0,0,-200,0],[0,1])
    beam=[]
    for n in (10,20,40):
        _,nodes,cells,weights=generate(n)
        u,r=read_dat(folder/f'beam{n}.dat')
        d=sum(u[i][1]*w for i,w in weights.items())
        fy=sum(r[i][1] for i in range(1,10))
        mz=sum(nodes[i-1][0]*r[i][1]-nodes[i-1][1]*r[i][0] for i in range(1,10))
        beam.append({'longitudinal_elements':n,'nodes':len(nodes),'cells':len(cells),'tip_traction_weighted_displacement_mm':d,'support_force_N':fy,'support_moment_Nmm':mz})
        assert abs(fy-200)<=.001 and abs(mz-20000)<=.1
    delta=abs(beam[-1]['tip_traction_weighted_displacement_mm']-1000*bu[2]) / abs(1000*bu[2])
    assert delta<.01
    return {'external':'CalculiX 2.20','triangle':tri,
       'solid_beam':{'model':'C3D8I; distinct continuum model compared to Euler-Bernoulli line beam; not a same-element equivalence test',
       'mechfem_tip_displacement_mm':float(bu[2]*1000),'mechfem_support_force_N':float(br[0]),
       'mechfem_support_moment_Nmm':float(br[1]*1000),'refinement':beam,'finest_relative_difference':float(delta)}}
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    print(json.dumps(compare(p.parse_args().folder),indent=2,allow_nan=False))
