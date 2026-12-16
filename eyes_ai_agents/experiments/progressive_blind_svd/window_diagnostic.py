"""Post-evaluation algebraic diagnostic only; no refit, optimizer or new seed."""
import cmath,hashlib,json,math
from pathlib import Path
P=Path(__file__).resolve().parent;sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def decomposition(rows,n,k):
    matrix=[[0j]*n for _ in rows]
    for m,row in enumerate(rows):
        for t,c in enumerate(row):matrix[m][c]+=cmath.rect(1,2*math.pi*k*t/n)
    length_terms=[sum((cmath.rect(1,2*math.pi*k*t/n) for t in range(len(row))),0j)/n for row in rows]
    assert all(abs(sum(row)/n-mu)<1e-10 for row,mu in zip(matrix,length_terms))
    total=sum(abs(z)**2 for row in matrix for z in row);nuisance=n*sum(abs(mu)**2 for mu in length_terms);centered=sum(abs(z-mu)**2 for row,mu in zip(matrix,length_terms) for z in row)
    assert abs(total-centered-nuisance)<1e-8
    return {'mode':k,'total_energy':total,'length_only_energy':nuisance,'centered_energy':centered,'length_only_fraction':nuisance/total,'maximum_absolute_row_mean':max(map(abs,length_terms))}
def main():
    inp=json.loads((P/'0_original_input.json').read_text());rows=inp['prefixes'];records=[decomposition(rows,83,k) for k in range(1,42)]
    # A structurally unrelated literal relabelling/rearrangement has the same row means.
    rngrows=[[(17*c+31+t)%83 for t,c in enumerate(row)] for row in rows];other=[decomposition(rngrows,83,k) for k in range(1,42)]
    assert [r['length_only_energy'] for r in records]==[r['length_only_energy'] for r in other]
    out={'status':'PASS_POSTFIT_LENGTH_ONLY_FOURIER_COMPONENT_IDENTITY','evaluation_timing':'After failed N164 fits and audit; no centered SVD, refit, selection or recovery test run.','records':records,'same_length_transformed_fixture':True,'input_sha256':sha(P/'0_original_input.json'),'failed_pair_audit_sha256':sha(P/'0_audit.json'),'diagnostic_sha256':sha(Path(__file__)),'scope':'Exact row sum determined by lengths; centering removes a known input-independent component. Energy identity does not prove it caused failure or that centered initialization would recover keys.'};(P/'window_diagnostic.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'status':out['status'],'largest_fraction':max(records,key=lambda r:r['length_only_fraction']),'smallest_fraction':min(records,key=lambda r:r['length_only_fraction'])}))
if __name__=='__main__':main()
