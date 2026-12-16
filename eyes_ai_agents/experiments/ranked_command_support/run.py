from concurrent.futures import ThreadPoolExecutor
import hashlib,importlib.util,itertools,json,random,struct,subprocess,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
HELPER=ROOT/'experiments/ranked_moving_triples/run.py'
sp=importlib.util.spec_from_file_location('rank_helper',HELPER);old=importlib.util.module_from_spec(sp);sp.loader.exec_module(old)
ALL=list(itertools.combinations(range(9),3));TOTAL=1143408
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def initial(p,head):return {m:(-1 if i==0 else i-1) for i,m in enumerate(old.chart(p))},head[:]
def encrypt(word,board,head):
    board=board.copy();head=head[:];out=[]
    for code in word:
        assert 1<=code<=83;p=ALL[code];before=sum(1<<x for x in head[:3]);after=sum(1<<head[i] for i in p)
        assert board[after]!=-1;out.append(board[after]);head=[head[i] for i in p]+[head[i] for i in range(9) if i not in p]
        board[before],board[after]=board[after],board[before]
    return out,board,head
def decrypt(seq,board,head):
    board=board.copy();head=head[:];word=[]
    for c in seq:
        target=next(m for m,label in board.items() if label==c);p=tuple(i for i,x in enumerate(head) if target>>x&1);code=ALL.index(p);assert code>0
        word.append(code);before=sum(1<<x for x in head[:3]);head=[head[i] for i in p]+[head[i] for i in range(9) if i not in p]
        board[before],board[target]=board[target],board[before]
    return word,board,head
def source(rows,seed,order):
    rng=random.Random(seed);p=dict(order=order,blank=rng.randrange(84),a=rng.randrange(1,83),b=rng.randrange(83));ch=old.chart(p)
    first=[c for c in range(9) if ch[0]>>c&1];rest=[c for c in range(9) if c not in first];head=rng.sample(first,3)+rng.sample(rest,6)
    alphabet=sorted(rng.sample(range(1,84),37));commands={};out={};board,h=initial(p,head)
    for name,row in rows.items():
        w=[rng.choice(alphabet) for _ in row];commands[name]=w;out[name]=encrypt(w,board,h)[0]
    return dict(seed=seed,parameters=p,head=head,alphabet=alphabet,commands=commands,full=out)
def census(name,rows,cuts):
    tp=old.paths(rows);data=bytearray(struct.pack('<I',9))
    for panel in rows:data+=struct.pack('<I',cuts[panel])+bytes(tp[panel][:cuts[panel]])
    ip=HERE/(name+'.input.bin');ip.write_bytes(data);started=time.monotonic()
    def chunk(j):
        first=TOTAL*j//16;last=TOTAL*(j+1)//16;op=HERE/(name+f'_{j:02}.support.bin')
        try:
            p=subprocess.run([str(HERE/'support.exe'),str(ip),str(first),str(last),str(op)],capture_output=True,text=True,timeout=120)
            assert p.returncode==0,(p.returncode,p.stdout,p.stderr);assert op.stat().st_size==3*(last-first)
            return dict(chunk=j,start=first,end=last,status='COMPLETE',output=op.name,sha256=sha(op),native=json.loads(p.stdout))
        except subprocess.TimeoutExpired:return dict(chunk=j,start=first,end=last,status='UNKNOWN_TIMEOUT')
    with ThreadPoolExecutor(max_workers=16) as pool:chunks=list(pool.map(chunk,range(16)))
    if not all(c['status']=='COMPLETE' for c in chunks):return dict(name=name,chunks=chunks,complete=False,elapsed=time.monotonic()-started)
    minimum=84;first_minimum=None;number=0
    for ck in chunks:
        for i,(stop,count) in enumerate(struct.iter_unpack('<HB',(HERE/ck['output']).read_bytes())):
            if count<minimum:minimum=count;first_minimum=ck['start']+i;number=0
            if count==minimum:number+=1
    return dict(name=name,chunks=chunks,complete=True,elapsed=time.monotonic()-started,minimum_forced_support=minimum,
                first_minimum_chart=first_minimum,minimum_charts=number,input_sha256=sha(ip))
def diagnostic(inp,rec,cuts):
    p=old.params(rec['first_minimum_chart']);ch=old.chart(p);head=[c for c in range(9) if ch[0]>>c&1]+[c for c in range(9) if not ch[0]>>c&1]
    board,hh=initial(p,head);data={};training=set();tailset=set();predictions=True
    for panel,row in inp['full'].items():
        cut=cuts[panel];prefix,after,at=decrypt(row[:cut],board,hh);training.update(prefix)
        tail,end,last=decrypt(row[cut:],after,at);tailset.update(tail)
        if 'commands' in inp:
            prediction=encrypt(inp['commands'][panel][cut:],after,at)[0];ok=prediction==row[cut:];predictions&=ok
            data[panel]=dict(prefix_commands=prefix,tail_commands=tail,predicted=prediction,prediction_matches=ok)
        else:data[panel]=dict(prefix_commands=prefix,tail_commands=tail)
    return dict(parameters=p,head=head,panels=data,training_command_support=sorted(training),tail_command_support=sorted(tailset),
                novel_tail_commands=sorted(tailset-training),source_prediction_passed=predictions if 'commands' in inp else None)
def main():
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036;cuts={n:4*len(row)//5 for n,row in rows.items()}
    controls=json.loads((ROOT/'experiments/short_lag_resync_audit/controls.json').read_bytes())
    inputs={f'source{i}':source(rows,790000+i,i) for i in range(2)};inputs['actual']=dict(full=rows)
    for i in range(2):inputs[f'control{i}']=dict(full=controls[i]['full'],seed=controls[i]['seed'])
    (HERE/'inputs.json').write_text(json.dumps(dict(cuts=cuts,cases=inputs),indent=2)+'\n');records=[]
    for name,inp in inputs.items():
        if name=='actual' and not all(r.get('diagnostic',{}).get('source_prediction_passed',False) for r in records):break
        print('START',name,flush=True);rec=census(name,inp['full'],cuts)
        if rec['complete']:rec['diagnostic']=diagnostic(inp,rec,cuts)
        records.append(rec)
        paths=[ROOT/'data/corpus.json',ROOT/'experiments/short_lag_resync_audit/controls.json',HELPER,old.CODEC,ROOT/'experiments/ranked_moving_triples/census.c']
        paths += [HERE/p for p in ['PLAN.md','run.py','support.c','support.exe','audit.c','audit.exe','inputs.json']]
        result=dict(hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths},cuts=cuts,training_symbols=sum(cuts.values()),records=records)
        (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
        print('DONE',name,'bound',rec.get('minimum_forced_support'),'charts_at_bound',rec.get('minimum_charts'),'prediction',rec.get('diagnostic',{}).get('source_prediction_passed'),'seconds',round(rec['elapsed'],2),flush=True)
    print('FINISHED',flush=True)

if __name__=='__main__':main()
