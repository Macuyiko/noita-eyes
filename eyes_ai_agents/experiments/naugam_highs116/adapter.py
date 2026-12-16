import hashlib
import importlib.util
import json
from pathlib import Path
import highspy
import numpy as np
from scipy.sparse import vstack,csc_matrix

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path); module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module); return module

dense=load('frozen_dense_N846',ROOT/'experiments/naugam_swap_flow/run.py')
oracle=load('independent_flow_N846',ROOT/'experiments/naugam_swap_flow/check.py')
assert sha(ROOT/'experiments/naugam_swap_flow/run.py')=='2e29205a3ee6b751c652ae828a6fd8b8ae56db9f50d66d1b585928ec1613966c'

def fingerprint(matrix,cost,lower,upper,rowlower,rowupper,integer):
    matrix=matrix.tocsc(); matrix.sum_duplicates(); matrix.sort_indices()
    h=hashlib.sha256()
    h.update(json.dumps(matrix.shape).encode())
    for values,dtype in [(matrix.indptr,'<i8'),(matrix.indices,'<i8'),(matrix.data,'<f8'),(cost,'<f8'),
                         (lower,'<f8'),(upper,'<f8'),(rowlower,'<f8'),(rowupper,'<f8'),(integer,'u1')]:
        h.update(np.asarray(values,dtype=dtype).tobytes())
    return h.hexdigest()

def transfer(mod,seconds):
    h=highspy.Highs(); assert h.version()=='1.16.0'
    choices=dict(time_limit=float(seconds),threads=16,parallel='on',presolve='on')
    options={}
    for name,value in choices.items():
        status=h.setOptionValue(name,value); assert status==highspy.HighsStatus.kOk
        status,returned=h.getOptionValue(name); assert status==highspy.HighsStatus.kOk and returned==value
        options[name]=returned
    matrix=vstack([mod['eq'],mod['ub']],format='csc'); matrix.sum_duplicates(); matrix.sort_indices()
    rowlower=np.r_[mod['b'],np.full(len(mod['bub']),-np.inf)]; rowupper=np.r_[mod['b'],mod['bub']]
    n=mod['variables']; cost=np.zeros(n); integer=np.ones(n,dtype=np.uint8)
    model=highspy.HighsModel(); lp=model.lp_
    lp.num_col_=n; lp.num_row_=matrix.shape[0]; lp.col_cost_=cost
    lp.col_lower_=mod['bounds'][:,0]; lp.col_upper_=mod['bounds'][:,1]
    lp.row_lower_=rowlower; lp.row_upper_=rowupper
    lp.integrality_=[highspy.HighsVarType.kInteger]*n
    lp.a_matrix_.format_=highspy.MatrixFormat.kColwise
    lp.a_matrix_.start_=matrix.indptr; lp.a_matrix_.index_=matrix.indices; lp.a_matrix_.value_=matrix.data
    assert h.passModel(model)==highspy.HighsStatus.kOk
    expected=fingerprint(matrix,cost,mod['bounds'][:,0],mod['bounds'][:,1],rowlower,rowupper,integer)
    back=h.getLp(); assert back.a_matrix_.format_==highspy.MatrixFormat.kColwise
    returned=csc_matrix((np.asarray(back.a_matrix_.value_),np.asarray(back.a_matrix_.index_),np.asarray(back.a_matrix_.start_)),shape=matrix.shape)
    actual=fingerprint(returned,back.col_cost_,back.col_lower_,back.col_upper_,back.row_lower_,back.row_upper_,
                       [int(v) for v in back.integrality_])
    assert actual==expected,(actual,expected)
    extension=Path(highspy._core.__file__)
    return h,dict(version=h.version(),options=options,canonical_input_sha256=expected,native_roundtrip_sha256=actual,
                  columns=n,rows=matrix.shape[0],nonzeros=matrix.nnz,highspy_binary_path=str(extension),highspy_binary_sha256=sha(extension))
