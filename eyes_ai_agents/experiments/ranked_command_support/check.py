from concurrent.futures import ThreadPoolExecutor
from itertools import combinations,permutations,product
import hashlib,json,math,struct,subprocess,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
ALL=list(combinations(range(9),3));MASKS=[sum(1<<c for c in p) for p in ALL]
ORDER=[MASKS,[sum(1<<c for c in p) for p in sorted(ALL,key=lambda p:sum(math.comb(c,i+1) for i,c in enumerate(p)))]]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def chart(p):
    seq=ORDER[p['order']];k=p['blank'];rest=seq[:k]+seq[k+1:]
    return [seq[k]]+[rest[(p['a']*c+p['b'])%83] for c in range(83)]
def tokens(rows):
    out={}
    for name,row in rows.items():
        places={c:c+1 for c in range(83)};blank=0;path=[]
        for c in row:old=places[c];path.append(old);places[c]=blank;blank=old
        out[name]=path
    return out
def initial(key):
    ch=chart(key['parameters']);board=[None]*84;board[MASKS.index(ch[0])]=-1
    for c,m in enumerate(ch[1:]):board[MASKS.index(m)]=c
    head=key['head'][:];assert sorted(head)==list(range(9)) and sum(1<<c for c in head[:3])==ch[0]
    return board,head
def decode(row,board,head):
    board=board[:];head=head[:];out=[]
    for c in row:
        target=board.index(c);mask=MASKS[target];positions=tuple(i for i,x in enumerate(head) if mask>>x&1);code=ALL.index(positions);assert code>0
        out.append(code);old=MASKS.index(sum(1<<x for x in head[:3]));head=[head[i] for i in positions]+[head[i] for i in range(9) if i not in positions]
        board[old],board[target]=board[target],board[old]
    return out,board,head
def emit(word,board,head):
    board=board[:];head=head[:];out=[]
    for code in word:
        assert 1<=code<=83;positions=ALL[code];old=MASKS.index(sum(1<<c for c in head[:3]));new=MASKS.index(sum(1<<head[i] for i in positions))
        assert board[new]!=-1;out.append(board[new]);head=[head[i] for i in positions]+[head[i] for i in range(9) if i not in positions]
        board[old],board[new]=board[new],board[old]
    return out,board,head
def reverse(word,board,head):
    board=board[:];head=head[:]
    for code in reversed(word):
        p=ALL[code];order=list(p)+[i for i in range(9) if i not in p];previous=[None]*9
        for j,i in enumerate(order):previous[i]=head[j]
        now=MASKS.index(sum(1<<c for c in head[:3]));before=MASKS.index(sum(1<<c for c in previous[:3]))
        board[now],board[before]=board[before],board[now];head=previous
    return board,head
def tiny():
    triples=list(combinations(range(5),3));tests=0
    for history in product(triples,repeat=2):
        scores=[int(c<3) for c in range(5)]
        for i,p in enumerate(history):
            for c in p:scores[c]+=1<<(i+1)
        for target in triples:
            candidates=set()
            for a in permutations(range(3)):
                for b in permutations(range(3,5)):
                    h=list(a+b)
                    for p in history:h=[c for c in h if c in p]+[c for c in h if c not in p]
                    candidates.add(tuple(i for i,c in enumerate(h) if c in target))
            unique=all(len({c in target for c in range(5) if scores[c]==v})==1 for v in set(scores))
            assert unique==(len(candidates)==1);tests+=1
    return tests
def main():
    started=time.monotonic();r=json.loads((HERE/'result.json').read_bytes());inp=json.loads((HERE/'inputs.json').read_bytes())
    for p,h in r['hashes'].items():assert sha(ROOT/p)==h,p
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert corpus==inp['cases']['actual']['full'] and sum(map(len,corpus.values()))==1036
    cuts=inp['cuts'];assert cuts=={n:4*len(row)//5 for n,row in corpus.items()}==r['cuts'];total=sum(cuts.values());jobs=[]
    controls=json.loads((ROOT/'experiments/short_lag_resync_audit/controls.json').read_bytes())
    for i in range(2):assert controls[i]['full']==inp['cases'][f'control{i}']['full']
    summaries=[]
    for rec in r['records']:
        name=rec['name'];case=inp['cases'][name];rows=case['full'];tp=tokens(rows);raw=bytearray(struct.pack('<I',9))
        for n in rows:raw+=struct.pack('<I',cuts[n])+bytes(tp[n][:cuts[n]])
        assert (HERE/(name+'.input.bin')).read_bytes()==raw and sha(HERE/(name+'.input.bin'))==rec['input_sha256']
        assert rec['complete'] and len(rec['chunks'])==16;count_min=0;first_min=None;observed_min=84
        for j,ck in enumerate(rec['chunks']):
            assert ck['status']=='COMPLETE' and ck['start']==1143408*j//16 and ck['end']==1143408*(j+1)//16
            file=HERE/ck['output'];assert file.stat().st_size==3*(ck['end']-ck['start']) and sha(file)==ck['sha256']
            for offset,(stop,count) in enumerate(struct.iter_unpack('<HB',file.read_bytes())):
                assert stop<total and 0<=count<=83
                if count<observed_min:observed_min=count;count_min=0;first_min=ck['start']+offset
                if count==observed_min:count_min+=1;assert stop==total-1
            jobs.append((name,ck,rec['minimum_forced_support']))
        assert (observed_min,count_min,first_min)==(rec['minimum_forced_support'],rec['minimum_charts'],rec['first_minimum_chart'])
    def audit_job(job):
        name,ck,bound=job;out=HERE/(name+f"_{ck['chunk']:02}.audit.json")
        p=subprocess.run([str(HERE/'audit.exe'),str(HERE/(name+'.input.bin')),str(HERE/ck['output']),str(ck['start']),str(ck['end']),str(bound),str(out)],capture_output=True,text=True,timeout=120)
        assert p.returncode==0,(name,ck['chunk'],p.returncode,p.stdout,p.stderr)
        receipt=json.loads(out.read_bytes());assert receipt['checked']==ck['end']-ck['start'] and receipt['minimum']==bound
        return dict(name=name,chunk=ck['chunk'],sha256=sha(out),**receipt)
    with ThreadPoolExecutor(max_workers=16) as pool:audits=list(pool.map(audit_job,jobs))
    for rec in r['records']:
        name=rec['name'];case=inp['cases'][name];diag=rec['diagnostic'];key=dict(parameters=diag['parameters'],head=diag['head'])
        idx=rec['first_minimum_chart'];b=idx%83;idx//=83;a=idx%82+1;idx//=82;k=idx%84;o=idx//84
        assert diag['parameters']==dict(order=o,blank=k,a=a,b=b)
        m=chart(diag['parameters'])[0];assert diag['head']==[c for c in range(9) if m>>c&1]+[c for c in range(9) if not m>>c&1]
        board,head=initial(key);training=set();reserved=set()
        for panel,row in case['full'].items():
            cut=cuts[panel];prefix,after,at=decode(row[:cut],board,head);tail,end,last=decode(row[cut:],after,at)
            training.update(prefix);reserved.update(tail);assert prefix==diag['panels'][panel]['prefix_commands'] and tail==diag['panels'][panel]['tail_commands']
            if 'commands' in case:
                pred,bb,hh=emit(case['commands'][panel][cut:],after,at);assert pred==row[cut:]==diag['panels'][panel]['predicted']
                back,bh=reverse(prefix+case['commands'][panel][cut:],bb,hh);assert back==board and bh==head
        assert sorted(training)==diag['training_command_support'] and sorted(reserved-training)==diag['novel_tail_commands']
        assert len(training)>=rec['minimum_forced_support']
        if 'commands' in case:
            supplied=dict(parameters=case['parameters'],head=case['head']);original,h=initial(supplied)
            assert len(set(case['alphabet']))==37
            for panel,row in case['full'].items():
                words,b,h1=decode(row,original,h);assert words==case['commands'][panel] and set(words)<=set(case['alphabet'])
                back,bh=reverse(words,b,h1);assert back==original and bh==h
        parts=[x for x in audits if x['name']==name];assert sum(x['complete_minimum_witnesses'] for x in parts)==rec['minimum_charts']
        summaries.append(dict(name=name,minimum_forced_support=rec['minimum_forced_support'],minimum_charts=rec['minimum_charts'],all_charts_checked=sum(x['checked'] for x in parts),decoded_training_support=len(training),novel_tail_commands=sorted(reserved-training),source_forecast_passed=diag['source_prediction_passed']))
    out=dict(status='PASS',summaries=summaries,native_audits=audits,tiny_oracle_cases=tiny(),training_symbols=total,reserved_symbols=1036-total,
             all_support_receipts_independently_checked=True,seconds=time.monotonic()-started,result_sha256=sha(HERE/'result.json'),checker_sha256=sha(Path(__file__)))
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='native_audits'}),flush=True)

if __name__=='__main__':main()
