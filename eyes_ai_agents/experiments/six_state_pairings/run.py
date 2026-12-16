from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random

from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent
H,K,V=6,37,83
MOVES=((1,0,3,2,5,4),(5,2,1,4,3,0))


def digest(x):
    return sha256(json.dumps(x).encode()).hexdigest()


def replay(rows,table,code_count):
    recipes=[0]*code_count+[1]*(K-code_count)
    read=[]
    for s,row in enumerate(table):
        left=sorted(c for c,m in enumerate(row) if m==0)
        right=sorted(c for c,m in enumerate(row) if m==1)
        assert len(left)==code_count and len(right)==K-code_count
        read.append(left+right)
    for s in range(H):
        for p in range(K):
            ns=MOVES[recipes[p]][s]
            assert MOVES[recipes[p]][ns]==s
            assert read[s][p] not in read[ns]
    words=[]
    for row in rows:
        current=0
        decoded=[]
        for c in row:
            p=read[current].index(c)
            decoded.append(p)
            current=MOVES[recipes[p]][current]
        words.append(decoded)
    return dict(code_recipes=recipes,readouts=read,words=words,key_sha256=digest((recipes,read)))


def plant(lengths,seed):
    rng=Random(seed)
    count=15
    recipes=[0]*count+[1]*(K-count)
    bins=[]
    for p,r in enumerate(recipes):
        left,right=[],[]
        for s,t in enumerate(MOVES[r]):
            if s>=t:
                continue
            if rng.randrange(2):
                s,t=t,s
            left.append((s,p))
            right.append((t,p))
        bins.extend([left,right])
    for j in rng.sample(range(len(bins)),9):
        bins.append([bins[j].pop()])

    def valid(group):
        sources={s for s,p in group}
        targets={MOVES[recipes[p]][s] for s,p in group}
        return len(sources)==len(group) and not sources&targets

    for _ in range(3500):
        i,j=rng.sample(range(len(bins)),2)
        a,b=rng.randrange(len(bins[i])),rng.randrange(len(bins[j]))
        first,second=bins[i].copy(),bins[j].copy()
        first[a],second[b]=second[b],first[a]
        if valid(first) and valid(second):
            bins[i],bins[j]=first,second
    names=rng.sample(range(V),V)
    read=[[None]*K for _ in range(H)]
    for c,group in zip(names,bins,strict=True):
        for s,p in group:
            assert read[s][p] is None
            read[s][p]=c
    words=[[rng.randrange(K) for _ in range(n)] for n in lengths]
    rows=[]
    for word in words:
        state=0
        output=[]
        for p in word:
            output.append(read[state][p])
            state=MOVES[recipes[p]][state]
        rows.append(output)
    table=[[-1]*V for _ in range(H)]
    for s,row in enumerate(read):
        for p,c in enumerate(row):
            table[s][c]=recipes[p]
    replay(rows,table,count)
    assert len({c for row in rows for c in row})==V
    return dict(rows=rows,read=read,recipes=recipes,words=words,
                source_sha256=digest((recipes,read)),words_sha256=digest(words))


def solve(rows,scope,seconds=65):
    m=cp_model.CpModel()
    available=[[m.new_bool_var(f'a{s}_{c}') for c in range(V)] for s in range(H)]
    table=[[[m.new_bool_var(f'm{s}_{c}_{h}') for h in (0,1)] for c in range(V)] for s in range(H)]
    count=m.new_int_var(1,K-1,'number_of_A_codes')
    for s in range(H):
        m.add(sum(available[s])==K)
        m.add(sum(c[0] for c in table[s])==count)
        for c in range(V):
            m.add(sum(table[s][c])==available[s][c])
            for h in (0,1):
                m.add_implication(table[s][c][h],available[MOVES[h][s]][c].Not())
    for c in range(V):
        m.add_bool_or(available[s][c] for s in range(H))

    widths=(2,3) if scope=='full' else (2,)
    for length in widths:
        factors=sorted({(i%2,*row[i:i+length]) for row in rows for i in range(len(row)-length+1)})
        for parity,*grams in factors:
            options=[]
            for s in range(parity,H,2):
                for h in (0,1):
                    t=MOVES[h][s]
                    if length==2:
                        partial=[(table[s][grams[0]][h],available[t][grams[1]])]
                    else:
                        partial=[(table[s][grams[0]][h],table[t][grams[1]][k],
                                  available[MOVES[k][t]][grams[2]]) for k in (0,1)]
                    for literals in partial:
                        gate=m.new_bool_var('factor_supported')
                        m.add_bool_and(literals).only_enforce_if(gate)
                        options.append(gate)
            m.add_bool_or(options)

    if scope=='full':
        root=[m.new_constant(int(s==0)) for s in range(H)]
        prefix={():root}
        for row in rows:
            front=()
            for at,c in enumerate(row):
                extended=front+(c,)
                if extended not in prefix:
                    child=[m.new_bool_var(f's{len(prefix)}_{s}') if s%2!=(at%2)
                           else m.new_constant(0) for s in range(H)]
                    m.add_exactly_one(child)
                    before=prefix[front]
                    for s in range(at%2,H,2):
                        m.add_bool_or([before[s].Not(),available[s][c]])
                        for h in (0,1):
                            m.add_bool_or([before[s].Not(),table[s][c][h].Not(),child[MOVES[h][s]]])
                    prefix[extended]=child
                front=extended
        m.add(prefix[(rows[0][0],)][1]==1)
    solver=cp_model.CpSolver()
    solver.parameters.num_workers=16
    solver.parameters.max_time_in_seconds=seconds
    solver.parameters.log_search_progress=True
    solver.parameters.log_to_stdout=False
    log=[]
    solver.log_callback=log.append
    response=solver.solve(m)
    result=dict(scope=scope,status=solver.status_name(response),seconds=solver.wall_time,
                branches=solver.num_branches,conflicts=solver.num_conflicts,
                search_started=any('Starting search' in line for line in log),
                log_tail=''.join(log)[-2500:])
    if response in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        next_=[[next((k for k in (0,1) if solver.value(v[k])),-1) for v in row] for row in table]
        a=solver.value(count)
        result.update(table=next_,code_count_a=a)
        if scope=='full':
            result['key']=replay(rows,next_,a)
    return result


def main():
    raw=(HERE.parent.parent/'data'/'corpus.json').read_bytes()
    src=json.loads(raw)
    full=[src['full'][n] for n in src['names']]
    assert len(full)==9 and sum(map(len,full))==1036
    positive=plant(list(map(len,full)),1233001)
    positive['fit']=solve(positive['rows'],'full')
    print('plant',positive['fit']['status'],positive['fit']['branches'],flush=True)
    trials=[]
    for offset in (0,1):
        rows=[q[offset:] for q in full]
        if 'key' in positive['fit']:
            q=solve(rows,'full')
            print('Eyes',offset,'full',q['status'],q['search_started'],flush=True)
            trials.append(dict(offset=offset,**q))
        if not trials or trials[-1]['offset']!=offset or trials[-1]['status']=='UNKNOWN':
            diagnostic=solve(rows,'pairs')
            print('Eyes',offset,'pairs',diagnostic['status'],diagnostic['search_started'],flush=True)
            trials.append(dict(offset=offset,**diagnostic))
    output=dict(corpus_sha256=sha256(raw).hexdigest(),
                driver_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                workers=16,seconds=65,plant=positive,trials=trials)
    (HERE/'result.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
