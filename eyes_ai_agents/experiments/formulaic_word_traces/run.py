from pathlib import Path
import hashlib,importlib.util,json,subprocess,sys,time
import numpy as np
from numba import njit

P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

@njit
def first_conflict(text,sa,sb,rules):
    for z in range(len(rules)):
        i,j,k=rules[z];same=True
        for d in range(k):
            if text[sa+i+d]!=text[sb+j+d]:same=False;break
        if same:return z
    return -1

def search(text,prefixes,raw):
    spec=importlib.util.spec_from_file_location('source_trace_helper',P.parent/'source_word_traces/run.py')
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    rules=m.constraints(raw);arrays={id(v):np.array(v,dtype=np.int64).reshape((-1,3)) for v in rules.values()}
    data=np.frombuffer(text.encode('ascii'),dtype=np.uint8)
    def conflict(unused,sa,sb,rr):
        index=first_conflict(data,sa,sb,arrays[id(rr)])
        return rr[index] if index>=0 else None
    m.conflict=conflict
    return m.search(text,prefixes,raw,rules)

def main():
    if len(sys.argv)>1:
        name=sys.argv[1]
        prior=json.loads((P.parent/'formulaic_source/result.json').read_text())
        full=json.loads((R/'data/corpus.json').read_text())['full']
        raw={n:full[n][1:] for n in ['E1','W1','E2']}
        text=(P.parent/'formulaic_source'/(name+'.normalized.txt')).read_text()
        prefixes=[x['prefix'] for x in prior['sources'][name]['result']['p24']]
        result=search(text,prefixes,raw)
        (P/(name+'.search.json')).write_text(json.dumps(result,indent=2)+'\n')
        return
    cp=R/'data/corpus.json';full=json.loads(cp.read_text())['full']
    assert sum(map(len,full.values()))==1036
    oldpath=P.parent/'source_word_traces/result.json'
    old=json.loads(oldpath.read_text(encoding='utf-8'))['calibration']
    calibration=search(old['source'],[old['plain']['E1'][:24]],old['raw'])
    assert not calibration['limited'] and any(x['starts']==old['truth'] for x in calibration['survivors'])
    mapping={c:chr(97+(ord(c)-97+7)%26) for c in 'abcdefghijklmnopqrstuvwxyz'}
    changed=''.join(mapping[c] for c in old['source'])
    control=search(changed,[changed[old['truth']['E1']:old['truth']['E1']+24]],old['raw'])
    assert control['survivors']==[dict(x,prefix=''.join(mapping[c] for c in x['prefix'])) for x in calibration['survivors']]
    assert first_conflict(np.array([0,0,0,0],dtype=np.uint8),0,0,np.array([[1,2,2]],dtype=np.int64))==0
    deps=[cp,P/'PLAN.md',Path(__file__),P.parent/'source_word_traces/run.py',oldpath,
          P.parent/'formulaic_source/result.json']+[P.parent/'formulaic_source'/(n+'.normalized.txt') for n in ['bible','holmes']]
    result={'hashes':{str(p.relative_to(R)):sha(p) for p in deps},'calibration':calibration,
            'control_calibration':control,'sources':{},'terminal':False}
    def save():(P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    save()
    for name in ['bible','holmes']:
        start=time.monotonic()
        try:
            p=subprocess.run([sys.executable,'-X','utf8','-B',str(Path(__file__)),name],capture_output=True,text=True,timeout=180)
            assert p.returncode==0,p.stderr
            got=json.loads((P/(name+'.search.json')).read_text())
            result['sources'][name]={'status':'UNKNOWN_LIMIT' if got['limited'] else 'COMPLETE','result':got,'seconds':time.monotonic()-start}
            print(name,'self', {n:sum(v is None for v in cases.values()) for n,cases in got['selfcases'].items()},
                  'triples',got['cartesian_considered'],'pairs',len(got['paircases']),'survivors',len(got['survivors']),'limited',got['limited'],flush=True)
        except subprocess.TimeoutExpired:
            result['sources'][name]={'status':'UNKNOWN_TIMEOUT','seconds':time.monotonic()-start}
            print(name,'UNKNOWN_TIMEOUT',flush=True)
        save()
    result['terminal']=True;save()

if __name__=='__main__':main()
