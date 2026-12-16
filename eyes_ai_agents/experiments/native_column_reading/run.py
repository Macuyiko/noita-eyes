from pathlib import Path
import collections,hashlib,json,random,sys
import numpy as np
import numba

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.case_sensitive_homophony.model import build
from experiments.numeric_middle_deck.run import fit

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def order(n,columns):return [26*r+c for c in columns for r in range((n+25)//26) if 26*r+c<n]
def routed(rows,columns):return {name:[row[i] for i in order(len(row),columns)] for name,row in rows.items()}

def plant(rows,m,index,seed):
    reserved=m['values'][8*len(m['values'])//10:];offset=(len(reserved)-1036)*(index+1)//3
    at=offset;plain={};rawplain={}
    for name,row in rows.items():
        p=reserved[at:at+len(row)].tolist();at+=len(row);assert len(p)==len(row)
        plain[name]=p;rp=[None]*len(row)
        for i,ch in zip(order(len(row),range(26)),p):rp[i]=ch
        rawplain[name]=rp
    counts=collections.Counter(ch for p in plain.values() for ch in p)
    need_two={a for rp in rawplain.values() for a,b in zip(rp,rp[1:]) if a==b}
    alloc={ch:2 if ch in need_two else 1 for ch in counts};assert sum(alloc.values())<=83
    while sum(alloc.values())<83:
        ch=max(alloc,key=lambda x:(counts[x]/(alloc[x]+1),-x));alloc[ch]+=1
    rng=random.Random(seed);ids=list(range(83));rng.shuffle(ids);key=[0]*83;pools={};at=0
    for ch in sorted(alloc):
        pools[ch]=ids[at:at+alloc[ch]];at+=alloc[ch]
        for token in pools[ch]:key[token]=ch
    raw={}
    for name,rp in rawplain.items():
        out=[]
        for ch in rp:
            legal=[v for v in pools[ch] if not out or v!=out[-1]]
            assert legal;out.append(rng.choice(legal))
        raw[name]=out
    read=routed(raw,range(26))
    assert {n:[key[v] for v in row] for n,row in read.items()}==plain
    assert all(a!=b for row in raw.values() for a,b in zip(row,row[1:]))
    return {'seed':seed,'offset':offset,'raw':raw,'plaintext':plain,'key':key,
            'key_sha256':digest(key),'raw_sha256':digest(raw),'plaintext_sha256':digest(plain)}

def main():
    for n in range(1,158):
        indices=order(n,range(26));assert sorted(indices)==list(range(n))
        read=[list(range(n))[i] for i in indices];back=[None]*n
        for i,v in zip(indices,read):back[i]=v
        assert back==list(range(n))
    cp=ROOT/'data/corpus.json';corpus=json.loads(cp.read_text(encoding='utf-8'));rows=corpus['full']
    assert sum(map(len,rows.values()))==1036
    columns=list(range(26));random.Random(326100).shuffle(columns)
    deps=[cp,HERE/'PLAN.md',HERE/'AMENDMENT.md',HERE/'run.offset_initial.py',HERE/'result.offset_initial.json',Path(__file__),ROOT/'experiments/complete_visible_format/result.json',
          ROOT/'experiments/case_sensitive_homophony/model.py',ROOT/'experiments/numeric_middle_deck/run.py',
          ROOT/'experiments/homophonic_language/run.py',ROOT/'experiments/homophonic_language/language.py']
    report={'hashes':{str(p.relative_to(ROOT)):sha(p) for p in deps},'columns':list(range(26)),
            'control_columns':columns,'raw_index_maps':{n:order(len(row),range(26)) for n,row in rows.items()},
            'coordinates':'raw0based headerinclusive halfopen; decoded per-panel column-route0based halfopen; all1036',
            'versions':{'numpy':np.__version__,'numba':numba.__version__},'calibration_generation':'source-length-fractions-v2','profiles':[],'terminal':False}
    def save():(HERE/'result.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for lang in ('en','fi'):
        m=build(lang)
        entry={'language':lang,'model':{k:m[k] for k in ('alphabet','source_sha256','normalized_sha256','model_sha256')},
               'plants':[plant(rows,m,i,326501+10000*(lang=='fi')+i) for i in (0,1)],'fits':[]}
        report['profiles'].append(entry);save()
        for i,p in enumerate(entry['plants']):
            f=fit(routed(p['raw'],range(26)),0,m,326601+10000*(lang=='fi')+10*i)
            if f['status']=='HEURISTIC_CANDIDATE':
                right=0
                for name,truth in p['plaintext'].items():
                    cut=2*len(truth)//3
                    right+=sum(a==b for a,b in zip(truth[cut:],f['decoded'][name][cut:]))
                f['suffix_accuracy']=right/348
            else:f['suffix_accuracy']=0
            entry['fits'].append(f);save();print(lang,'plant',i,f['suffix_accuracy'],flush=True)
    report['gate_pass']=all(f['status']=='HEURISTIC_CANDIDATE' and f['suffix_accuracy']>=.9 for e in report['profiles'] for f in e['fits']);save()
    if report['gate_pass']:
        for entry in report['profiles']:
            lang=entry['language'];m=build(lang)
            for dataset,cols in [('actual',range(26)),('control',columns)]:
                data=routed(rows,cols);f=fit(data,0,m,326201+10000*(lang=='fi')+(10 if dataset=='control' else 0))
                entry[dataset]={'tokens':data,'fit':f};save();print(lang,dataset,'DONE',flush=True)
    report['terminal']=True;save()

if __name__=='__main__':main()
