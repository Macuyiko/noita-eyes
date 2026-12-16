import collections,hashlib,itertools,json,random,time
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
LENGTHS=dict(zip(['E1','W1','E2','W2','E3','W3','E4','W4','E5'],[98,102,117,101,136,123,118,119,113]))
PG=['E1','W1','E2'];QG=['E4','W4','E5']
def lcp(a,b):
    n=0
    for x,y in zip(a,b):
        if x!=y:break
        n+=1
    return n
def signature(rows):return {a+'/'+b:lcp(rows[a],rows[b]) for a,b in itertools.combinations(LENGTHS,2)}
def assign(text,positions,depth,leaves,forbid=()):
    domains={name:{} for name in leaves}
    for pos in positions:
        ext=text[pos+depth]
        if ext in forbid:continue
        for name in leaves:
            if len(text)-pos>=LENGTHS[name]:domains[name].setdefault(ext,pos)
    def visit(i,used,out):
        if i==len(leaves):return out
        name=leaves[i]
        for ext,pos in sorted(domains[name].items()):
            if ext not in used:
                hit=visit(i+1,used|{ext},dict(out,**{name:pos}))
                if hit is not None:return hit
        return None
    return visit(0,set(),{})
def occurrences(text,prefix):
    pos=text.find(prefix)
    while pos>=0:
        yield pos
        pos=text.find(prefix,pos+1)
def search(text):
    limit=max(0,len(text)-min(LENGTHS.values())+1)
    order=sorted(range(limit),key=lambda p:text[p:p+25])
    candidates={}
    for depth,leaves in [(24,PG),(20,QG)]:
        records=[]
        for prefix,iterator in itertools.groupby(order,key=lambda p:text[p:p+depth]):
            positions=list(iterator)
            if len(positions)<3:continue
            witness=assign(text,positions,depth,leaves)
            if witness is not None:records.append(dict(prefix=prefix,leaves=witness))
        candidates[str(depth)]=records
    qcomplete=[]
    for item in candidates['20']:
        prefix=item['prefix']
        e3=next((p for p in occurrences(text,prefix[:9]) if len(text)-p>=LENGTHS['E3'] and text[p+9]!=prefix[9]),None)
        if e3 is None:continue
        pair=assign(text,[p for p in occurrences(text,prefix[:5]) if len(text)-p>=98],5,['W2','W3'],forbid=[prefix[5]])
        if pair is None:continue
        qcomplete.append(dict(prefix=prefix,leaves=dict(item['leaves'],E3=e3,**pair)))
    witness=None
    for p in candidates['24']:
        for q in qcomplete:
            if p['prefix'][:2]==q['prefix'][:2] and p['prefix'][2]!=q['prefix'][2]:
                witness=dict(p['leaves'],**q['leaves']);break
        if witness is not None:break
    return dict(length=len(text),eligible_starts=limit,p24=candidates['24'],q20=candidates['20'],q_complete=qcomplete,witness=witness)
def main():
    rng=random.Random(250001);prefixes={}
    for n,ch in zip(PG,'ghi'):prefixes[n]='abc'+'x'*21+ch
    q5='abdxx';q9=q5+'e'+'x'*3;q20=q9+'f'+'x'*10
    prefixes.update(W2=q5+'g',W3=q5+'h',E3=q9+'g')
    for n,ch in zip(QG,'ghi'):prefixes[n]=q20+ch
    rows={n:prefixes[n]+''.join(rng.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(LENGTHS[n]-len(prefixes[n]))) for n in LENGTHS}
    encoded={n:[(ord(ch)-97+i)%83 for i,ch in enumerate(row)] for n,row in rows.items()}
    assert signature(rows)==signature(encoded)
    source='zz'.join(rows.values());positive=search(source);assert positive['witness'] is not None
    chosen={n:source[p:p+LENGTHS[n]] for n,p in positive['witness'].items()};assert signature(chosen)==signature(rows)
    damaged='zz'.join(('z'+row[1:]) if n in PG else row for n,row in rows.items())
    negative=search(damaged);assert negative['witness'] is None
    uniform=search('a'*len(source));assert uniform['witness'] is None
    cp=R/'data/corpus.json';assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    c=json.loads(cp.read_text())['full'];assert sum(map(len,c.values()))==1036 and {n:len(a)-1 for n,a in c.items()}==LENGTHS
    sig=signature({n:a[1:] for n,a in c.items()});assert sig==signature(rows)
    sources={};receipts={};start=time.monotonic()
    for mode in ['fi_letters','fi_space']:
        path=P.parent/'lumikki_rank_source'/(mode+'.normalized.txt');text=path.read_text(encoding='utf-8')
        sources[mode]=search(text);receipts[mode]=dict(path=str(path.relative_to(R)),sha256=sha(path))
        if sources[mode]['witness'] is not None:
            chosen={n:text[p:p+LENGTHS[n]] for n,p in sources[mode]['witness'].items()};assert signature(chosen)==sig
    raw=P.parent/'lumikki_rank_source/raw_collection.txt'
    result=dict(corpus_sha256=sha(cp),code_sha256=sha(Path(__file__)),plan_sha256=sha(P/'PLAN.md'),raw_source_sha256=sha(raw),normalized=receipts,target_signature=sig,sources=sources,calibration=dict(rows=rows,encoded=encoded,source=source,positive=positive,damaged=damaged,negative=negative,uniform=uniform),seconds=time.monotonic()-start)
    (P/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({mode:{k:len(v) if isinstance(v,list) else v for k,v in value.items()} for mode,value in sources.items()},ensure_ascii=False))
if __name__=='__main__':main()
