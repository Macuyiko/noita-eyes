from concurrent.futures import ProcessPoolExecutor
from itertools import combinations,permutations
from collections import Counter
import hashlib,json,math,struct,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
ALL=list(combinations(range(9),3));MASKS=[sum(1<<c for c in p) for p in ALL]
ORDERS=[MASKS,[sum(1<<c for c in p) for p in sorted(ALL,key=lambda p:sum(math.comb(c,i+1) for i,c in enumerate(p)))]]
REST=[[order[:k]+order[k+1:] for k in range(84)] for order in ORDERS]
MEMBERS=[tuple(c for c in range(9) if m>>c&1) for m in range(512)]
FORBIDDEN={(0,1,2),(0,1,3),(0,3,4),(3,4,5)}
ALLOWED=[p for p in ALL if p not in FORBIDDEN]

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def param(index):
    b=index%83;index//=83;a=index%82+1;index//=82;return index//84,index%84,a,b
def masks(p):
    o,k,a,b=p['order'],p['blank'],p['a'],p['b'];return [ORDERS[o][k]]+[REST[o][k][(a*c+b)%83] for c in range(83)]
def token_paths(rows):
    out={}
    for name,row in rows.items():
        tile_to_slot={c:c+1 for c in range(83)};empty=0;seq=[]
        for c in row:
            old=tile_to_slot[c];seq.append(old);tile_to_slot[c]=empty;empty=old
        out[name]=seq
    return out

def check_chunk(job):
    name,ck,rows,cuts=job;path=HERE/ck['output'];assert sha(path)==ck['sha256']
    targets=list(token_paths(rows).values());lengths=list(cuts.values());locations=[(p,i) for p,n in enumerate(lengths) for i in range(n)]
    certs=path.read_bytes();assert len(certs)==2*(ck['end']-ck['start']);checked=0;survivors=[]
    for offset,(site,) in enumerate(struct.iter_unpack('<H',certs)):
        key=ck['start']+offset
        if site==65535:survivors.append(key);continue
        assert site<len(locations);panel,pos=locations[site];o,k,a,b=param(key);blank=ORDERS[o][k];choices=REST[o][k]
        history=[int(blank>>c&1) for c in range(9)];timebit=2
        for token in targets[panel][:pos]:
            m=blank if token==0 else choices[(a*(token-1)+b)%83]
            for c in MEMBERS[m]:history[c]+=timebit
            timebit*=2
        token=targets[panel][pos];selected=blank if token==0 else choices[(a*(token-1)+b)%83]
        groups={}
        for c,h in enumerate(history):groups.setdefault(h,[]).append(c)
        possible={()};index=0
        for h in sorted(groups,reverse=True):
            group=groups[h];n=sum(bool(selected>>c&1) for c in group)
            possible={p+q for p in possible for q in combinations(range(index,index+len(group)),n)};index+=len(group)
        assert possible and possible.issubset(FORBIDDEN),(name,key,site,possible)
        checked+=1
    assert checked+len(survivors)==ck['end']-ck['start']
    return dict(name=name,chunk=ck['chunk'],rejections=checked,survivors=survivors)

def initial(key):
    chart=masks(key['parameters']);head=key['head'][:];assert sorted(head)==list(range(9))
    assert sum(1<<c for c in head[:3])==chart[0]
    board={chart[0]:-1};board.update({m:c for c,m in enumerate(chart[1:])});assert len(board)==84
    return board,head
def decrypt(seq,board,head):
    board=board.copy();head=head[:];word=[]
    for c in seq:
        target=next(m for m,label in board.items() if label==c);p=tuple(i for i,x in enumerate(head) if target>>x&1)
        assert p in ALLOWED;word.append(ALLOWED.index(p));old=sum(1<<x for x in head[:3])
        head=[head[i] for i in p]+[head[i] for i in range(9) if i not in p];board[old],board[target]=board[target],board[old]
    return word,board,head
def encrypt(word,board,head):
    board=board.copy();head=head[:];out=[]
    for code in word:
        p=ALLOWED[code];old=sum(1<<x for x in head[:3]);target=sum(1<<head[i] for i in p)
        assert board[target]!=-1;out.append(board[target]);head=[head[i] for i in p]+[head[i] for i in range(9) if i not in p]
        board[old],board[target]=board[target],board[old]
    return out,board,head
def reverse(word,board,head):
    board=board.copy();head=head[:]
    for code in reversed(word):
        p=ALLOWED[code];order=list(p)+[i for i in range(9) if i not in p];previous=[None]*9
        for new,old in enumerate(order):previous[old]=head[new]
        current=sum(1<<x for x in head[:3]);old=sum(1<<x for x in previous[:3])
        board[current],board[old]=board[old],board[current];head=previous
    return board,head

def main():
    result=json.loads((HERE/'result.json').read_bytes());inputs=json.loads((HERE/'inputs.json').read_bytes())
    for p,h in result['hashes'].items():assert sha(ROOT/p)==h,p
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert inputs['cases']['actual']['full']==corpus and sum(map(len,corpus.values()))==1036
    cuts=inputs['cuts'];assert cuts=={n:4*len(row)//5 for n,row in corpus.items()}==result['cuts']
    # Colex is lex under card reflection and reversed ranks. The two survivors
    # in each source need not be counted as independent keys.
    reflect=lambda mask:sum(1<<(8-c) for c in MEMBERS[mask])
    assert all(ORDERS[1][k]==reflect(ORDERS[0][83-k]) for k in range(84))
    assert all(REST[1][k][r]==reflect(REST[0][83-k][82-r]) for k in range(84) for r in range(83))
    controls=json.loads((ROOT/'experiments/short_lag_resync_audit/controls.json').read_bytes())
    for i in range(2):
        assert inputs['cases'][f'control{i}']['full']==controls[i]['full']
        for name,row in corpus.items():
            control=controls[i]['full'][name];assert Counter(row)==Counter(control) and Counter(zip(row,row[1:]))==Counter(zip(control,control[1:]))
    jobs=[];receipt_info=[]
    for rec in result['records']:
        name=rec['name'];rows=inputs['cases'][name]['full'];expected=bytearray(struct.pack('<I',9));tp=token_paths(rows)
        for panel in rows:expected+=struct.pack('<I',cuts[panel])+bytes(tp[panel][:cuts[panel]])
        assert (HERE/(name+'.input.bin')).read_bytes()==expected and sha(HERE/(name+'.input.bin'))==rec['input_sha256']
        assert rec['complete'];chunks=rec['chunks'];assert len(chunks)==16
        assert [c['start'] for c in chunks]==[1143408*j//16 for j in range(16)] and [c['end'] for c in chunks]==[1143408*(j+1)//16 for j in range(16)]
        for ck in chunks:assert ck['status']=='COMPLETE';jobs.append((name,ck,rows,cuts))
    started=time.monotonic()
    with ProcessPoolExecutor(max_workers=16) as pool:
        audited=list(pool.map(check_chunk,jobs))
    for rec in result['records']:
        name=rec['name'];parts=[x for x in audited if x['name']==name]
        survivors=sorted(k for x in parts for k in x['survivors']);assert survivors==rec['chart_survivors']
        inp=inputs['cases'][name];key=rec['key']
        if key:
            o,k,a,b=param(key['index']);assert key['parameters']==dict(order=o,blank=k,a=a,b=b)
            board,head=initial(key)
            # Enforce the declared first-chart/first-head selection, without
            # using any reserved input or output to select a key.
            assert [x['index'] for x in rec['frames']]==survivors[:len(rec['frames'])]
            for frame_rec in rec['frames']:
                po,pk,pa,pb=param(frame_rec['index']);cp=dict(order=po,blank=pk,a=pa,b=pb)
                cm=masks(cp);first=MEMBERS[cm[0]];rest=tuple(c for c in range(9) if c not in first)
                seq=(a+b for a in permutations(first) for b in permutations(rest));count=0
                for initial_head in seq:
                    count+=1;legal=True
                    for panel,path in token_paths(inp['full']).items():
                        hh=list(initial_head)
                        for token in path[:cuts[panel]]:
                            mm=cm[token];positions=tuple(i for i,c in enumerate(hh) if mm>>c&1)
                            if positions in FORBIDDEN:legal=False;break
                            hh=[c for c in hh if mm>>c&1]+[c for c in hh if not mm>>c&1]
                        if not legal:break
                    if legal:
                        assert frame_rec['found'] and frame_rec['index']==key['index'] and list(initial_head)==key['head'];break
                assert count==frame_rec['frames_tried']
                if not frame_rec['found']:assert count==4320 and not legal
            for panel,row in inp['full'].items():
                cut=cuts[panel];prefix,after,at=decrypt(row[:cut],board,head);assert prefix==key['training_commands'][panel]
                if 'commands' in inp:
                    tail=inp['commands'][panel][cut:];pred,end,last=encrypt(tail,after,at);assert pred==row[cut:]
                    assert rec['evaluation']['panels'][panel]['predicted']==pred and rec['evaluation']['passed']
                    fullword=prefix+tail;again,bb,hh=encrypt(fullword,board,head);assert again==row
                    back,bh=reverse(fullword,bb,hh);assert back==board and bh==head
                else:
                    valid=rec['evaluation']['panels'][panel]['legal']
                    try:tail=decrypt(row[cut:],after,at)[0];got=True
                    except (AssertionError,StopIteration):got=False
                    assert got==valid
        if 'parameters' in inp:
            original=dict(parameters=inp['parameters'],head=inp['head']);board,head=initial(original)
            truth=((inp['parameters']['order']*84+inp['parameters']['blank'])*82+inp['parameters']['a']-1)*83+inp['parameters']['b'];assert truth in survivors
            for panel,row in inp['full'].items():
                word,b,h=decrypt(row,board,head);assert word==inp['commands'][panel]
                back,bh=reverse(word,b,h);assert back==board and bh==head
        receipt_info.append(dict(name=name,charts=1143408,rejections=sum(p['rejections'] for p in parts),survivor_charts=len(survivors),key=bool(key),reserved_passed=rec.get('evaluation',{}).get('passed')))
    out=dict(status='PASS',receipts=receipt_info,all_native_rejections_independently_verified=True,
        first_key_selection_independently_checked=True,lex_colex_card_reflection_gauge_verified=True,
        audit_seconds=time.monotonic()-started,training_symbols=sum(cuts.values()),reserved_symbols=1036-sum(cuts.values()),
        result_sha256=sha(HERE/'result.json'),checker_sha256=sha(Path(__file__)))
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out),flush=True)

if __name__=='__main__':main()
