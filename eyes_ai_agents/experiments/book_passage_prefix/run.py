import csv,hashlib,html,io,itertools,json,random,re,unicodedata
from collections import defaultdict
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
LENGTHS=dict(zip(['E1','W1','E2','W2','E3','W3','E4','W4','E5'],[98,102,117,101,136,123,118,119,113]))
PANEL_P=['E1','W1','E2'];PANEL_Q3=['E4','W4','E5']
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()

def normalize(text,mode):
    text=html.unescape(unicodedata.normalize('NFC',text).lower())
    for a,b in [(r'\n','\n'),(r'\r','\r'),(r'\t','\t')]:text=text.replace(a,b)
    text=re.sub(r'<[^>]*>','',text)
    if mode=='letters':return ''.join(c for c in text if 'a'<=c<='z')
    if mode=='space':return ' '.join(''.join(c if 'a'<=c<='z' else ' ' for c in text).split())
    assert mode=='printable';return ' '.join(text.split())

def lcp(a,b):
    for i,(x,y) in enumerate(zip(a,b)):
        if x!=y:return i
    return min(len(a),len(b))

def signature(rows):return {a+'/'+b:lcp(rows[a],rows[b]) for a,b in itertools.combinations(LENGTHS,2)}

def indexes(pool):
    idx={d:defaultdict(list) for d in [2,5,9,20,24]}
    for key,text in sorted(pool.items()):
        for start in range(max(0,len(text)-min(LENGTHS.values())+1)):
            for d in idx:idx[d][text[start:start+d]].append((key,start))
    return idx

def assign(pool,positions,depth,leaves,forbid=()):
    domains={name:{} for name in leaves}
    for key,start in positions:
        text=pool[key];ch=text[start+depth]
        if ch in forbid:continue
        for name in leaves:
            if len(text)-start>=LENGTHS[name]:domains[name].setdefault(ch,[key,start])
    def visit(i,used,out):
        if i==len(leaves):return out
        name=leaves[i]
        for ch,pos in sorted(domains[name].items()):
            if ch not in used:
                ans=visit(i+1,used|{ch},dict(out,**{name:pos}))
                if ans is not None:return ans
        return None
    return visit(0,set(),{})

def search(pool):
    idx=indexes(pool);stages={}
    for depth,leaves in [(24,PANEL_P),(20,PANEL_Q3)]:
        hits=[]
        for prefix,positions in sorted(idx[depth].items()):
            if len(positions)<3:continue
            leaves_found=assign(pool,positions,depth,leaves)
            if leaves_found is not None:hits.append(dict(prefix=prefix,leaves=leaves_found))
        stages[str(depth)]=hits
    qcomplete=[]
    for item in stages['20']:
        prefix=item['prefix'];e3=next(([key,start] for key,start in idx[9][prefix[:9]] if len(pool[key])-start>=LENGTHS['E3'] and pool[key][start+9]!=prefix[9]),None)
        if e3 is None:continue
        pair=assign(pool,idx[5][prefix[:5]],5,['W2','W3'],forbid=[prefix[5]])
        if pair is not None:qcomplete.append(dict(prefix=prefix,leaves=dict(item['leaves'],E3=e3,**pair)))
    witness=None
    for p in stages['24']:
        for q in qcomplete:
            if p['prefix'][:2]==q['prefix'][:2] and p['prefix'][2]!=q['prefix'][2]:
                witness=dict(p['leaves'],**q['leaves']);break
        if witness is not None:break
    return dict(normalized_characters=sum(map(len,pool.values())),eligible_starts=sum(max(0,len(t)-97) for t in pool.values()),p24=stages['24'],q20=stages['20'],q_complete=qcomplete,witness=witness)

def main():
    rng=random.Random(264001);prefixes={}
    for n,ch in zip(PANEL_P,'ghi'):prefixes[n]='abc'+'x'*21+ch
    q5='abdxx';q9=q5+'e'+'x'*3;q20=q9+'f'+'x'*10
    prefixes.update(W2=q5+'g',W3=q5+'h',E3=q9+'g')
    for n,ch in zip(PANEL_Q3,'ghi'):prefixes[n]=q20+ch
    rows={n:prefixes[n]+''.join(rng.choice('abcdefghijklmnopqrstuvwxyz0123456789 .,!?') for _ in range(LENGTHS[n]-len(prefixes[n]))) for n in LENGTHS}
    positive=search(rows);assert positive['witness'] is not None
    damaged={n:('z'+text[1:]) if n in PANEL_P else text for n,text in rows.items()}
    negative=search(damaged);assert negative['witness'] is None and len(negative['p24'])==len(positive['p24'])
    uniform=search({'one':'a'*1000});assert uniform['witness'] is None
    duplicates=search({str(i):rows['E1'] for i in range(9)});assert duplicates['witness'] is None
    cp=R/'data/corpus.json';raw=cp.read_bytes();assert sha(raw)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    full=json.loads(raw)['full'];assert sum(map(len,full.values()))==1036 and {n:len(t)-1 for n,t in full.items()}==LENGTHS
    sig=signature({n:t[1:] for n,t in full.items()});assert signature(rows)==sig
    source=P.parent/'book_source/resources/common.csv';data=source.read_bytes();assert sha(data)=='85e79ba15f8ce99449206500a7cc94c63154d4de37d34b049a71cedaa7119a0a'
    reader=csv.reader(io.StringIO(data.decode('utf-8-sig'),newline=''));header=next(reader);assert header.count('en')==1;col=header.index('en');fields={}
    for row in reader:
        if row and ('book' in row[0].lower() or 'tablet' in row[0].lower()):
            assert row[0] not in fields;fields[row[0]]=row[col]
    assert len(fields)==63
    sources={}
    for mode in ['letters','space','printable']:
        pool={k:normalize(t,mode) for k,t in fields.items()};found=search(pool)
        if found['witness'] is not None:
            chosen={n:pool[k][s:s+LENGTHS[n]] for n,(k,s) in found['witness'].items()};assert signature(chosen)==sig
        sources[mode]=dict(pool_sha256=sha(canonical(pool)),search=found)
    result=dict(corpus_sha256=sha(raw),source_sha256=sha(data),source_path=str(source.relative_to(R)),source_fields=sorted(fields),code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),target_signature=sig,sources=sources,calibration=dict(seed=264001,rows=rows,positive=positive,damaged=damaged,negative=negative,uniform=uniform,duplicates=duplicates),synthetic_input_sha256=sha(canonical(rows)))
    (P/'result.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps({m:{k:len(v) if isinstance(v,list) else v for k,v in rec['search'].items()} for m,rec in sources.items()},ensure_ascii=False))
if __name__=='__main__':main()
