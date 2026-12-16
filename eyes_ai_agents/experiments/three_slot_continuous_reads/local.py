import json
import sys
from pathlib import Path

from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
CORPUS=HERE.parents[1]/'data/corpus.json'
sys.path.insert(0,str(BASE/'three_slot_common_opening'))
from audit import digest, encode, load, read, transports


def solve(rows,chart,opening,pairs,budget,log):
    moves=transports(chart)
    n=len(moves[0])
    labels=sorted({c for row in rows for c in row[:28]} | {c for pair in pairs for c in pair})
    model=cp_model.CpModel()
    start={c:model.new_int_var(0,n-1,f'before25_{c}') for c in labels}
    model.add_all_different(start.values())
    # Use anonymous card labels to pin the slots the frozen opening determines.
    identity=list(range(n))
    anonymous=encode(opening,identity,moves)
    _, pivot=read(anonymous,identity,moves)
    opening_bindings=dict(zip(anonymous,rows[0][:24]))
    assert len(opening_bindings)==len(set(rows[0][:24]))
    for card in set(rows[0][:24]):
        token=next(a for a,c in opening_bindings.items() if c==card)
        model.add(start[card]==pivot.index(token))
    words=[]
    finals=[]
    for panel,row in enumerate(rows):
        state=start
        word=[]
        for t,card in enumerate(row[24:28]):
            actor=model.new_int_var(0,len(chart)-1,f'actor_{panel}_{t}')
            attach=model.new_int_var(0,n-1,f'attach_{panel}_{t}')
            model.add_element(actor,chart,attach)
            head=2*actor+1
            tail=head+1
            model.add(state[card]==head)
            next_state={c:model.new_int_var(0,n-1,f'p_{panel}_{t}_{c}') for c in labels}
            for c,slot in state.items():
                after=next_state[c]
                if c==card:
                    model.add(after==tail)
                    continue
                on_tail=model.new_bool_var(f't_{panel}_{t}_{c}')
                on_attach=model.new_bool_var(f'z_{panel}_{t}_{c}')
                model.add(slot==tail).only_enforce_if(on_tail)
                model.add(slot!=tail).only_enforce_if(~on_tail)
                model.add(slot==attach).only_enforce_if(on_attach)
                model.add(slot!=attach).only_enforce_if(~on_attach)
                model.add(after==attach).only_enforce_if(on_tail)
                model.add(after==head).only_enforce_if(on_attach)
                model.add(after==slot).only_enforce_if([~on_tail,~on_attach])
            word.append(actor)
            state=next_state
        words.append(word)
        finals.append(state)
    for a,b in pairs:
        model.add(finals[0][a]==finals[1][b])
    s=cp_model.CpSolver()
    s.parameters.max_time_in_seconds=budget
    s.parameters.num_search_workers=16
    s.parameters.log_search_progress=True
    s.parameters.log_to_stdout=False
    output=[]
    s.log_callback=output.append
    answer=s.solve(model)
    log.write_text('\n'.join(output),encoding='utf-8')
    report=dict(status=s.status_name(answer),seconds=s.wall_time,branches=s.num_branches,
                conflicts=s.num_conflicts,log_sha256=digest(log.read_bytes()),
                pairs=pairs,anchors=len(opening_bindings))
    if answer in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        cut=[None]*n
        for c,x in start.items():
            cut[s.value(x)]=c
        missing=iter(sorted(set(range(n))-set(labels)))
        cut=[next(missing) if c is None else c for c in cut]
        root=[cut[pivot.index(i)] for i in range(n)]
        decoded=[opening+[s.value(x) for x in word] for word in words]
        assert [encode(w,root,moves) for w in decoded]==[row[:28] for row in rows]
        a,b=[read(row[:28],root,moves)[1] for row in rows]
        assert all(a.index(x)==b.index(y) for x,y in pairs)
        report.update(deck=root,deck_sha256=digest(bytes(root)),words=decoded,cut_after_opening=cut)
    return report


def main():
    full,corpus_hash=load(CORPUS)
    parent,parent_hash=load(HERE/'result.json')
    prior,prior_hash=load(BASE/'three_slot_common_opening'/'result.json')
    assert corpus_hash==parent['corpus_sha256']==prior['corpus_sha256']
    assert sum(map(len,full['full'].values()))==1036
    rows=[full['full'][name][1:] for name in ('E1','W1')]
    known=parent['plant']['rows'][:2]
    report=dict(corpus_sha256=corpus_hash,source_sha256=digest(Path(__file__).read_bytes()),
                prior_sha256=prior_hash,parent_sha256=parent_hash,cases=[])

    def run(label,data,pairs,seconds):
        q=solve(data,prior['chart'],parent['opening'],pairs,seconds,HERE/(label+'.log'))
        q.update(label=label,budget=seconds)
        report['cases'].append(q)
        (HERE/'local.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
        print(label,q['status'],q['seconds'],flush=True)
        return q['status']

    control_pairs=sorted(set(zip(known[0][28:49],known[1][28:49])))
    if run('local_plant',known,control_pairs,50)!='OPTIMAL':
        return
    pairs=sorted(set(zip(rows[0][28:49],rows[1][28:49])))
    if run('local_eyes',rows,pairs,50)=='INFEASIBLE':
        run('local_eyes_moved',rows,[(a,b) for a,b in pairs if a!=b],25)
        run('local_eyes_fixed',rows,[(a,b) for a,b in pairs if a==b],25)


if __name__=='__main__':
    main()
