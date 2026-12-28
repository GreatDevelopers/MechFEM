import json
import numpy as np
import pytest
from mechfem import line_mesh, rectangular_mesh, cylindrical_surface_mesh, folded_surface_mesh, rectangular_plate, cylindrical_shell, folded_shell


def test_line_mesh():
    m=line_mesh(6,3)
    np.testing.assert_array_equal(m.nodes[:,0],[0,2,4,6]); np.testing.assert_array_equal(m.elements,[[0,1],[1,2],[2,3]])
    assert m.boundaries['start']==(0,) and m.boundaries['end']==(3,)
    assert not m.nodes.flags.writeable and not m.elements.flags.writeable


def test_rectangle_connectivity_orientation_and_solver():
    m=rectangular_mesh(2,1,3,2)
    assert m.nodes.shape==(12,2) and m.elements.shape==(6,4)
    for cell in m.elements:
        x,y=m.nodes[cell].T
        assert np.dot(x,np.roll(y,-1))-np.dot(y,np.roll(x,-1))>0
    assert m.boundaries['left']==(0,4,8) and m.boundaries['top']==(8,9,10,11)
    r=rectangular_plate(2,1,3,2,200e9,.3,.04,100,boundary='clamped')
    np.testing.assert_array_equal(r['nodes'],m.nodes); np.testing.assert_array_equal(r['elements'],m.elements)
    assert json.dumps(m.as_dict(),allow_nan=False)


def test_cylinder_periodic_seam_and_solver():
    m=cylindrical_surface_mesh(1,2,8,2)
    assert m.nodes.shape==(24,3) and m.elements.shape==(16,4)
    assert len(set(map(tuple,m.nodes)))==24
    np.testing.assert_array_equal(m.elements[7],[7,0,8,15])
    np.testing.assert_allclose(np.linalg.norm(m.nodes[:,:2],axis=1),1)
    r=cylindrical_shell(1,2,8,2,200e9,.3,.01,1000)
    np.testing.assert_array_equal(r['nodes'],m.nodes);np.testing.assert_array_equal(r['elements'],m.elements)


def test_fold_shared_nodes_and_solver():
    m=folded_surface_mesh(1,2,45,2,2)
    assert m.nodes.shape==(15,3) and m.elements.shape==(8,4)
    assert m.boundaries['fold']==(2,7,12)
    np.testing.assert_allclose(m.nodes[list(m.boundaries['fold'])][:,[0,2]],[[1,0],[1,0],[1,0]])
    r=folded_shell(1,2,45,2,2,200e9,.3,.03,100)
    np.testing.assert_array_equal(r['nodes'],m.nodes);np.testing.assert_array_equal(r['elements'],m.elements)

@pytest.mark.parametrize('func,args',[(line_mesh,(float('nan'),3)),(line_mesh,(1,True)),(rectangular_mesh,(1,1,400,400)),(rectangular_mesh,(1,1,2.0,2)),(cylindrical_surface_mesh,(1,2,7,2)),(folded_surface_mesh,(1,1,170,2,2))])
def test_invalid_mesh_rejected(func,args):
    with pytest.raises(ValueError):func(*args)
