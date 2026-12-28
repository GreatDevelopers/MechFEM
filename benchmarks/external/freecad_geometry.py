"""Independent actual FreeCAD geometry and FEM mesh object acceptance check."""
import json
import FreeCAD,Part,Fem
from solid_beam import generate
_,nodes,cells,_=generate(40)
shape=Part.makeBox(100,10,10,FreeCAD.Vector(0,-5,-5))
mesh=Fem.FemMesh()
for i,n in enumerate(nodes,1):mesh.addNode(*n,i)
for i,c in enumerate(cells,1):mesh.addVolume(c,i)
assert abs(shape.Volume-10000)<1e-8
assert mesh.NodeCount==369 and mesh.VolumeCount==160
print(json.dumps({'freecad_version':list(FreeCAD.Version()),'volume_mm3':shape.Volume,'fem_nodes':mesh.NodeCount,'fem_volume_elements':mesh.VolumeCount},indent=2))
