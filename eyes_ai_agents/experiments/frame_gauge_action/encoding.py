import hashlib,importlib.util,time
from pathlib import Path
import z3
R=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('pinned_finite_action_builder',R/'experiments/finite_action_functions/encoding.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
BuildLimit=old.BuildLimit

def solve(job,export_path=None):
    solver,functions,inverses,frames,frame_inverses,meta=old.build(job)
    n=job['degree'];reference=job['reference_panel'];u=job['raw'][reference][0];S=list(range(n));S[0],S[u]=S[u],S[0]
    for point,value in enumerate(S):solver.add(frames[reference](z3.BitVecVal(point,meta['width']))==z3.BitVecVal(value,meta['width']))
    meta.update(assertions=meta['assertions']+n,reference_panel=reference,fixed_frame=S)
    if export_path is not None:
        formula=solver.sexpr().encode()
        if len(formula)>64*1024**2:raise BuildLimit('FORMULA_BYTE_CAP')
        export_path.write_bytes(formula);meta.update(formula_sha256=hashlib.sha256(formula).hexdigest(),formula_bytes=len(formula))
    began=time.monotonic();answer=solver.check();meta['native_seconds']=time.monotonic()-began
    if answer==z3.unknown:return dict(status='UNKNOWN',reason=solver.reason_unknown(),**meta)
    if answer==z3.unsat:return dict(status='NATIVE_UNSAT_UNCERTIFIED',**meta)
    model=solver.model()
    def table(f):return [model.eval(f(i),model_completion=True).as_long() for i in range(n)]
    perms={c:table(f) for c,f in functions.items()};inv={c:table(f) for c,f in inverses.items()};Qs={name:table(f) for name,f in frames.items()}
    initials={name:[Qs[name][inv[text[0]][j]] for j in range(n)] for name,text in job['plain'].items()}
    return dict(status='SAT',permutations=perms,inverses=inv,frames=Qs,frame_inverses={name:table(f) for name,f in frame_inverses.items()},initials=initials,**meta)
