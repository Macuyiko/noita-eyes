"""No elimination: verify modular dependence certificates and frozen maps."""
import hashlib,importlib.util,itertools,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
r=json.loads((P/'result.json').read_text())
for key,p in [('corpus_sha256',R/'data/corpus.json'),('code_sha256',P/'run.py'),('plan_sha256',P/'PLAN.md')]:assert r[key]==sha(p.read_bytes())
full=json.loads((R/'data/corpus.json').read_text())['full'];assert sum(map(len,full.values()))==1036
charts=[(0,1)+p for p in itertools.permutations([2,3,4])];assert list(map(list,charts))==r['charts'] and r['training_pairs']==16

def vec(v,c):return [c[int(d)] for d in f'{v//25}{v%25//5}{v%5}']
def determinant(matrix):
    n=len(matrix);value=0
    for perm in itertools.permutations(range(n)):
        sign=(-1)**sum(perm[i]>perm[j] for i in range(n) for j in range(i+1,n));term=sign
        for i,j in enumerate(perm):term*=matrix[i][j]
        value+=term
    return value%5

def certificate(source,target,chart,cert):
    terms=cert['terms'];assert terms and len({i for i,c in terms})==len(terms)
    assert all(0<=i<16 and 1<=c<5 for i,c in terms)
    for k in range(4):
        assert sum(w*([1]+vec(source[i],chart))[k] for i,w in terms)%5==0
    j=cert['output_coordinate'];assert 0<=j<3
    residue=sum(w*vec(target[i],chart)[j] for i,w in terms)%5
    assert residue!=0
    return residue

def predict(values,key):
    chart=key['chart'];a=key['A'];b=key['b'];out=[]
    for v in values:
        x=vec(v,chart);y=[(sum(x[k]*a[j][k] for k in range(3))+b[j])%5 for j in range(3)]
        ds=[chart.index(t) for t in y];out.append(25*ds[0]+5*ds[1]+ds[2])
    return out

def verify_cases(source,target,cases):
    assert [c['chart'] for c in cases]==list(map(list,charts))
    for case in cases:
        chart=case['chart']
        if case['status']=='INCONSISTENT_PREFIX':assert certificate(source,target,chart,case['certificate'])==case['certificate']['residue'];continue
        assert case['status'] in ['COMPATIBLE_LOCAL_AFFINE_MAP','FROZEN_PREDICTION_FAIL','UNIQUE_SINGULAR']
        key=case['key'];assert key['chart']==chart and sha(canonical(key))==case['key_sha256']
        assert predict(source[:16],key)==target[:16]
        assert determinant([[1]+vec(s,chart) for s in source[:4]])!=0
        if case['status']=='UNIQUE_SINGULAR':assert determinant(key['A'])==0;continue
        assert determinant(key['A'])!=0
        preds=predict(source[16:],key);assert preds==case['predictions']
        correct=[i+16 for i,(a,b) in enumerate(zip(preds,target[16:],strict=True)) if a==b]
        wrong=[i+16 for i,(a,b) in enumerate(zip(preds,target[16:],strict=True)) if a!=b]
        assert correct==case['correct'] and wrong==case['wrong']
        assert case['status']==('FROZEN_PREDICTION_FAIL' if wrong else 'COMPATIBLE_LOCAL_AFFINE_MAP')

assert len(r['plants'])==6
for plant in r['plants']:
    key=plant['key'];assert sha(canonical(key))==plant['key_sha256'] and sha(canonical(plant['source']))==plant['input_sha256']
    assert len(plant['source'])==83 and plant['source'][:4]==[0,1,5,25]
    assert plant['source'][-8:]==plant['source'][:8]
    assert predict(list(range(125)),key)==plant['full_grid_output'] and sorted(plant['full_grid_output'])==list(range(125))
    assert predict(plant['source'],key)==plant['target']
    verify_cases(plant['source'],plant['target'],plant['results']);verify_cases(plant['source'],plant['damaged'],plant['negative'])
    winners=[c for c in plant['results'] if c['status']=='COMPATIBLE_LOCAL_AFFINE_MAP'];assert len(winners)==1 and winners[0]['key']==key and len(winners[0]['correct'])==67
    assert all(c['status'] in ['INCONSISTENT_PREFIX','FROZEN_PREDICTION_FAIL'] for c in plant['negative'])
    assert plant['damaged'][:16]==plant['target'][:16] and plant['damaged'][17:]==plant['target'][17:]

expected=[('H1','E2',39,'E2',74,32),('H2','E4',57,'E5',58,33),('H3','E4',68,'W4',71,34)]
transported=0;max_certificate_index=0
for record,(name,a,x,b,y,n) in zip(r['actual'],expected,strict=True):
    assert record['name']==name and record['left']==[a,x,x+n] and record['right']==[b,y,y+n]
    assert record['source']==full[a][x:x+n] and record['target']==full[b][y:y+n]
    assert [c['chart'] for c in record['results']]==list(map(list,charts))
    assert all(c['status']=='INCONSISTENT_PREFIX' for c in record['results'])
    for case in record['results']:
        assert certificate(record['source'],record['target'],case['chart'],case['certificate'])==case['certificate']['residue']
        max_certificate_index=max(max_certificate_index,max(i for i,w in case['certificate']['terms']))
    for chart in itertools.permutations(range(5)):
        # No reliance solely on gauge rhetoric: transport each short witness
        # and numerically verify it in every one of the120original charts.
        alpha=chart[0];beta=(chart[1]-alpha)%5;inv=pow(beta,-1,5)
        normalized=tuple((v-alpha)*inv%5 for v in chart);assert normalized in charts
        case=record['results'][charts.index(normalized)];residue=certificate(record['source'],record['target'],chart,case['certificate'])
        assert residue==case['certificate']['residue']*beta%5;transported+=1

# Post-target implementation edge guards, not a changed model or target run.
spec=importlib.util.spec_from_file_location('current_affine',P/'run.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
assert module.fit([0]*20,[0]*20,charts[0])['status']=='UNKNOWN_UNDERDETERMINED'
assert module.fit(list(range(20)),[0]*20,charts[0])['status']=='UNKNOWN_UNDERDETERMINED'
assert module.fit([0,1,5,25]*5,[0]*20,charts[0])['status']=='UNIQUE_SINGULAR'
bad=dict(r['actual'][0]['results'][0]['certificate']);bad['terms']=[]
try:certificate(r['actual'][0]['source'],r['actual'][0]['target'],charts[0],bad)
except AssertionError:pass
else:raise AssertionError('empty proof accepted')
assert max_certificate_index==4
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__).read_bytes()),result_sha256=sha((P/'result.json').read_bytes()),corpus_sha256=r['corpus_sha256'],code_sha256=r['code_sha256'],plan_sha256=r['plan_sha256'],actual_normalized_certificates=18,actual_all_chart_certificates=transported,actual_max_relative_pair_index=max_certificate_index,positive_maps=6,exact_frozen_synthetic_predictions=402,post_target_edge_guards=3,scope='Only constant direct F5^3 affine local maps under shared eye chart, not general affine ciphers/plaintext/language')
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
