from audit import literal_tokens
from check import HERE,ROOT,load_corpus
import hashlib,json
def hall(dom):
    owner={};assigned={}
    for c in dom:
        todo=[c];via={};seen={c}
        for label in todo:
            bits=dom[label]
            while bits:
                b=bits&-bits;bits-=b
                if b in via:continue
                via[b]=label
                if b not in owner:break
                child=owner[b]
                if child not in seen:seen.add(child);todo.append(child)
            else:continue
            while True:
                node=via[b];old=assigned.get(node)
                owner[b]=node;assigned[node]=b
                if old is None:break
                b=old
            break
        else:
            union=0
            for label in seen:union|=dom[label]
            assert union.bit_count()<len(seen)
            return sorted(seen)
    raise ValueError('unexpected physical matching below claimed optimum')
def run():
    w=json.loads((HERE/'width.json').read_text());proofs={}
    for begin in (0,1):
        r=w[str(begin)];K=r['best'];rows={k:v[begin:] for k,v in load_corpus().items()}
        wit=r['witness'];s=wit['stride']
        for name,row in rows.items():
            spare,*deck=wit['initial']
            for command,c in zip(wit['words'][name],row,strict=True):
                i=command-1;assert 0<=i<K and deck[i]==c
                spare,deck[i]=deck[i],spare
                deck=deck[-s:]+deck[:-s] if s else deck
        lookup=[[sum(1<<p for p in range(82) if (p+a*t)%82<K-1) for t in range(max(map(len,rows.values())))] for a in range(82)]
        for h in range(83):
            if any(row[0]==h for row in rows.values()):continue
            words=literal_tokens(rows,h)
            for a,allowed in enumerate(lookup):
                dom={c:(1<<82)-1 for c in range(83) if c!=h}
                for word in words.values():
                    for t,c in enumerate(word):dom[c]&=allowed[t]
                proofs[f'{begin}/{h}/{a}']=hall(dom)
    (HERE/'hall.json').write_text(json.dumps(proofs,separators=(',',':')))
    files=[HERE/x for x in ['width.json','hall.json','ties.json','certificates.json','check.py','ties.py','audit.py','hall.py','disjoint.py','disjoint.json']]+[ROOT/'data/corpus.json',ROOT/'experiments/reserve_permutation/engine.py']
    report=dict(sha256={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files},coordinates='zero-based header-inclusive half-open',hall_count=len(proofs),initial_keys_sha256_raw_bytes={k:hashlib.sha256(bytes(v['witness']['initial'])).hexdigest() for k,v in w.items()})
    (HERE/'result.json').write_text(json.dumps(report,indent=2))
    print('Hall witnesses',len(proofs))
if __name__=='__main__':run()

