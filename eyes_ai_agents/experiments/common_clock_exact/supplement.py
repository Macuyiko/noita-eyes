"""Post-evaluation adversarial proof fixture and descriptive proof-core inventory."""
import copy,gzip,hashlib,importlib.util,itertools,json
from pathlib import Path
from search import search
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('independent_certificate',P/'check.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
rows=[[0,0],[3,1,1],[4,2,2]];limits={'tests':20000000,'states':250000,'seconds':60};r=search(rows,5,2,limits);assert r['status']=='UNSAT' and any(n['kind']=='branch' for n in r['nodes']) and any(n['kind']=='empty' for n in r['nodes']);assert not any(len({(q[c]-t)%5 for row in rows for t,c in enumerate(row)})<=2 for q in itertools.permutations(range(5)));h.validate(r,rows,5,2)
# Relaxed independent translations can reuse rank1 for labels1/2, but a permutation cannot.
patterns=[{(rank-t)%5 for t in r['times'][c]} for c,rank in enumerate([0,1,1,4,4])];assert len(set().union(*patterns))==2
bad=copy.deepcopy(r);bad['nodes'][bad['root']]['children'].pop()
try:h.validate(bad,rows,5,2)
except AssertionError:rejected=True
else:rejected=False
assert rejected
with gzip.open(P/'target.json.gz','rt',encoding='utf8') as f:target=json.load(f)
core=sorted({target['anchor']}|{n['variable'] for n in target['nodes']});actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];first={name:row[0] for name,row in actual.items()};out={'status':'PASS_POSTFIT_NONTRIVIAL_BRANCH_HALL_FIXTURE','timing':'Added after the 32 preregistered tiny cases and actual certificate audit; no model/search/parameters/results changed. The original32 have no nontrivial closed branch nodes, so this supplements that coverage explicitly.','fixture_rows':rows,'fixture_cap':2,'fixture_result':r,'all120_q_oracle':'UNSAT','relaxed_noninjective_ranks':[0,1,1,4,4],'relaxed_union_size':2,'missing_allowed_branch_rejected':rejected,'actual_certificate_variables_including_anchor':core,'actual_core_first_cell_labels':sorted(set(core)&set(first.values())),'maximum_assigned_variables_in_actual_proof':max(int(n['used'],16).bit_count() for n in target['nodes']),'not_minimal_core_claim':True,'scope':'The ordinary-first assumption remains material; labels34 and80 occur as first cells. No body-only scope or minimality result follows from this inventory.','native_search_sha256':sha(P/'search.py'),'independent_checker_sha256':sha(P/'check.py'),'actual_proof_sha256':sha(P/'target.json.gz'),'code_sha256':sha(Path(__file__))};(P/'supplement.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'status':out['status'],'fixture_proof_nodes':len(r['nodes']),'actual_core_labels':core,'first_cell_intersection':out['actual_core_first_cell_labels']}))
