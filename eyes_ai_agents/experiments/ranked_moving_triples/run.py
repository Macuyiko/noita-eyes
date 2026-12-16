from concurrent.futures import ThreadPoolExecutor
import hashlib,importlib.util,itertools,json,random,struct,subprocess,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
CODEC=ROOT/'experiments/moving_triple_blank/codec.py'
sp=importlib.util.spec_from_file_location('triple_codec',CODEC);codec=importlib.util.module_from_spec(sp);sp.loader.exec_module(codec)
TRIPLES=list(itertools.combinations(range(9),3));MASKS=[sum(1<<c for c in t) for t in TRIPLES]
ORDERS=[MASKS,[sum(1<<c for c in t) for t in sorted(TRIPLES,key=lambda t:t[::-1])]]
TOTAL=2*84*82*83

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def params(index):
    b=index%83;index//=83;a=index%82+1;index//=82;return dict(order=index//84,blank=index%84,a=a,b=b)
def index(p):return (((p['order']*84+p['blank'])*82+p['a']-1)*83+p['b'])
def chart(p):
    order=ORDERS[p['order']];rest=order[:p['blank']]+order[p['blank']+1:]
    return [order[p['blank']]]+[rest[(p['a']*c+p['b'])%83] for c in range(83)]
def board(ch):
    out=[None]*84;out[MASKS.index(ch[0])]=-1
    for c,mask in enumerate(ch[1:]):out[MASKS.index(mask)]=c
    return out
def paths(rows):
    out={}
    for name,row in rows.items():
        loc=list(range(1,84));blank=0;out[name]=[]
        for c in row:
            target=loc[c];out[name].append(target);loc[c],blank=blank,target
    return out
def source(rows,seed,order):
    rng=random.Random(seed);p=dict(order=order,blank=rng.randrange(84),a=rng.randrange(1,83),b=rng.randrange(83));ch=chart(p)
    first=[c for c in range(9) if ch[0]>>c&1];rest=[c for c in range(9) if c not in first]
    head=rng.sample(first,3)+rng.sample(rest,6);commands={};ct={}
    for name,row in rows.items():
        w=[rng.randrange(80) for _ in row];commands[name]=w;ct[name]=codec.encrypt(w,board(ch),head)[0]
    return dict(seed=seed,parameters=p,head=head,commands=commands,full=ct)
def tiny():
    small=list(itertools.combinations(range(5),3));tests=0
    for history in itertools.product(small,repeat=2):
        scores=[int(c<3) for c in range(5)]
        for i,t in enumerate(history):
            for c in t:scores[c]+=1<<(i+1)
        groups=[[c for c in range(5) if scores[c]==v] for v in sorted(set(scores),reverse=True)]
        for target in small:
            exact=set()
            for first in itertools.permutations(range(3)):
                for rest in itertools.permutations(range(3,5)):
                    head=list(first+rest)
                    for h in history:head=[c for c in head if c in h]+[c for c in head if c not in h]
                    exact.add(tuple(i for i,c in enumerate(head) if c in target))
            predicted={()};offset=0
            for group in groups:
                k=len(set(group)&set(target));predicted={p+q for p in predicted for q in itertools.combinations(range(offset,offset+len(group)),k)};offset+=len(group)
            assert predicted==exact;tests+=1
    return tests
def census(name,rows,cuts):
    targets=paths(rows);data=bytearray(struct.pack('<I',9))
    for panel,row in rows.items():data+=struct.pack('<I',cuts[panel])+bytes(targets[panel][:cuts[panel]])
    ip=HERE/(name+'.input.bin');ip.write_bytes(data);begun=time.monotonic()
    def chunk(j):
        first=TOTAL*j//16;last=TOTAL*(j+1)//16;op=HERE/(name+f'_{j:02}.cert.bin')
        try:
            p=subprocess.run([str(HERE/'census.exe'),str(ip),str(first),str(last),str(op)],capture_output=True,text=True,timeout=120)
            assert p.returncode==0,(p.returncode,p.stdout,p.stderr)
            assert op.stat().st_size==2*(last-first)
            return dict(chunk=j,start=first,end=last,output=op.name,sha256=sha(op),native=json.loads(p.stdout),status='COMPLETE')
        except subprocess.TimeoutExpired:return dict(chunk=j,start=first,end=last,status='UNKNOWN_TIMEOUT')
    with ThreadPoolExecutor(max_workers=16) as pool:chunks=list(pool.map(chunk,range(16)))
    survivors=[]
    for ck in chunks:
        if ck['status']=='COMPLETE':
            survivors += [ck['start']+i for i,(v,) in enumerate(struct.iter_unpack('<H',(HERE/ck['output']).read_bytes())) if v==65535]
    return dict(chunks=chunks,chart_survivors=survivors,elapsed=time.monotonic()-begun,input_sha256=sha(ip),complete=all(c['status']=='COMPLETE' for c in chunks)),targets
def first_key(survivors,targets,cuts):
    tried=[];command={p:i for i,p in enumerate(codec.INPUTS)}
    for key_index in survivors:
        p=params(key_index);ch=chart(p);first=[c for c in range(9) if ch[0]>>c&1];rest=[c for c in range(9) if c not in first];count=0
        for a in itertools.permutations(first):
            for b in itertools.permutations(rest):
                count+=1;initial=a+b;ok=True;words={}
                for name,path in targets.items():
                    head=initial;w=[]
                    for token in path[:cuts[name]]:
                        selected=ch[token];positions=tuple(i for i,c in enumerate(head) if selected>>c&1)
                        if positions not in command:ok=False;break
                        w.append(command[positions]);head=tuple(c for c in head if selected>>c&1)+tuple(c for c in head if not selected>>c&1)
                    if not ok:break
                    words[name]=w
                if ok:return dict(index=key_index,parameters=p,head=list(initial),training_commands=words),tried+[dict(index=key_index,frames_tried=count,found=True)]
        tried.append(dict(index=key_index,frames_tried=count,found=False))
    return None,tried
def evaluate(inp,key,cuts):
    ch=chart(key['parameters']);initial=board(ch);heads=key['head'];out={};ok=True
    for name,row in inp['full'].items():
        cut=cuts[name];words,after,head=codec.decrypt(row[:cut],initial,heads);assert words==key['training_commands'][name]
        if 'commands' in inp:
            prediction=codec.encrypt(inp['commands'][name][cut:],after,head)[0]
            good=prediction==row[cut:];out[name]=dict(match=good,predicted=prediction,actual=row[cut:]);ok&=good
        else:
            try:
                tail=codec.decrypt(row[cut:],after,head)[0];out[name]=dict(legal=True,commands=tail)
            except ValueError:out[name]=dict(legal=False);ok=False
    return dict(passed=ok,panels=out)
def main():
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    cuts={n:4*len(row)//5 for n,row in rows.items()};fixtures=tiny()
    controls=json.loads((ROOT/'experiments/short_lag_resync_audit/controls.json').read_bytes())
    inputs={f'source{i}':source(rows,789000+i,i) for i in range(2)}
    inputs['actual']=dict(full=rows)
    for i in range(2):inputs[f'control{i}']=dict(full=controls[i]['full'],seed=controls[i]['seed'])
    (HERE/'inputs.json').write_text(json.dumps(dict(cuts=cuts,cases=inputs),indent=2)+'\n');records=[]
    for name,inp in inputs.items():
        if name=='actual' and not all(r.get('evaluation',{}).get('passed',False) for r in records):break
        print('START',name,flush=True);rec,targets=census(name,inp['full'],cuts);rec['name']=name
        key,tried=first_key(rec['chart_survivors'],targets,cuts) if rec['complete'] else (None,[])
        rec.update(key=key,frames=tried)
        if 'parameters' in inp:
            truth=index(inp['parameters']);rec['source_chart_retained']=truth in rec['chart_survivors'];assert rec['source_chart_retained']
        if key:rec['evaluation']=evaluate(inp,key,cuts)
        records.append(rec)
        files=[ROOT/'data/corpus.json',ROOT/'experiments/short_lag_resync_audit/controls.json',CODEC]+[HERE/p for p in ['PLAN.md','run.py','census.c','census.exe','inputs.json']]
        result=dict(hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in files},tiny_cases=fixtures,cuts=cuts,training_symbols=sum(cuts.values()),records=records)
        (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
        print('DONE',name,'charts',len(rec['chart_survivors']),'key',bool(key),'evaluation',rec.get('evaluation',{}).get('passed'),'seconds',round(rec['elapsed'],3),flush=True)
    print('FINISHED',flush=True)

if __name__=='__main__':main()
