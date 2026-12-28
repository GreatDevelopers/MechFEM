import numpy as np
import pytest
from mechfem._linalg import checked_cholesky
from mechfem import analyze_frame_modal
from mechfem.frame import assemble_frame_matrices

@pytest.mark.parametrize('failure',['raises','wrong','positive_wrong'])
def test_checked_cholesky_bad_backend(monkeypatch, failure):
    a=np.array([[52.3333333333333,0,0],[0,58.31428571428572,-16.44761904761905],[0,-16.44761904761905,5.980952380952381]])
    expect=np.linalg.cholesky(a)
    def bad(m):
        if failure=='raises':raise np.linalg.LinAlgError('bad backend')
        return np.eye(len(m))*(-2 if failure=='wrong' else 2)
    monkeypatch.setattr(np.linalg,'cholesky',bad)
    np.testing.assert_allclose(checked_cholesky(a),expect,rtol=1e-12,atol=1e-12)
    np.testing.assert_allclose(checked_cholesky(np.eye(3)),np.eye(3))
    with pytest.raises(np.linalg.LinAlgError):checked_cholesky([[1.,2.],[2.,1.]])
    with pytest.raises(np.linalg.LinAlgError):checked_cholesky([[1.,1.],[1.,1.]])

def test_modal_bad_backend_recovers_and_checks_physics(monkeypatch):
    args=([[0,0],[2,0]],[[0,1]],200e9,.01,8e-5,7850,[0,1,2])
    ref=analyze_frame_modal(*args)
    monkeypatch.setattr(np.linalg,'cholesky',lambda m:-2*np.eye(len(m)))
    result=analyze_frame_modal(*args)
    np.testing.assert_allclose(result['natural_frequencies'],ref['natural_frequencies'],rtol=1e-11)
    K,M=assemble_frame_matrices(*args[:-1]);phi=result['mode_shapes'][3:];lam=result['eigenvalues']
    np.testing.assert_allclose(phi.T@M[3:,3:]@phi,np.eye(3),atol=1e-10)
    np.testing.assert_allclose(K[3:,3:]@phi,M[3:,3:]@phi*lam,rtol=1e-9,atol=1e-7)
