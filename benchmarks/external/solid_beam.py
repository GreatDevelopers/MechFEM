"""Generate an independent C3D8I continuum beam input in N, mm, MPa.
No MechFEM meshing/assembly code is used. Uniform end-face traction is
integrated into nodal forces using bilinear patch weights.
"""
import argparse
from pathlib import Path

def generate(nx, ny=2, nz=2):
    if min(nx,ny,nz)<1: raise ValueError("positive mesh subdivisions required")
    nodes = [(100*i/nx, -5+10*j/ny, -5+10*k/nz) for i in range(nx+1) for j in range(ny+1) for k in range(nz+1)]
    def node(i,j,k): return i*(ny+1)*(nz+1)+j*(nz+1)+k+1
    cells=[]
    for i in range(nx):
        for j in range(ny):
            for k in range(nz):
                cells.append([node(i,j,k),node(i+1,j,k),node(i+1,j+1,k),node(i,j+1,k),
                              node(i,j,k+1),node(i+1,j,k+1),node(i+1,j+1,k+1),node(i,j+1,k+1)])
    weights={}
    for j in range(ny):
        for k in range(nz):
            for v in (node(nx,j,k),node(nx,j+1,k),node(nx,j,k+1),node(nx,j+1,k+1)):
                weights[v]=weights.get(v,0)+1/(4*ny*nz)
    assert abs(sum(weights.values())-1)<1e-12
    lines=['*HEADING','Independent continuum cantilever in N, mm, MPa','*NODE,NSET=ALL']
    lines += [f'{i},{x:.15g},{y:.15g},{z:.15g}' for i,(x,y,z) in enumerate(nodes,1)]
    lines += ['*ELEMENT,TYPE=C3D8I,ELSET=SOLID']+[','.join(map(str,[i,*c])) for i,c in enumerate(cells,1)]
    lines += ['*NSET,NSET=FIXED',','.join(str(node(0,j,k)) for j in range(ny+1) for k in range(nz+1)),
              '*MATERIAL,NAME=STEEL','*ELASTIC','210000,0.3','*SOLID SECTION,ELSET=SOLID,MATERIAL=STEEL',
              '*BOUNDARY','FIXED,1,3','*STEP','*STATIC','*CLOAD']
    lines += [f'{i},2,{-200*w:.15g}' for i,w in weights.items()]
    lines += ['*NODE PRINT,NSET=ALL','U,RF','*END STEP']
    return '\n'.join(lines)+'\n',nodes,cells,weights

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('nx',type=int)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    a.output.write_text(generate(a.nx)[0])
