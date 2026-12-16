import hashlib
import itertools
import json
from pathlib import Path
import random
import model
import physical
import base
from pysat.solvers import Solver

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def generated_targets(n,steps,rng):
    head=list(range(n));out=[];moves=physical.allowed(n)
    for _ in range(steps):
        p=rng.choice(moves);head=[head[i] for i in list(p)+[i for i in range(n) if i not in p]];out.append(sum(1<<c for c in head[:3]))
    return out


def cipher(chart,targets):
    board={7:-1,**{mask:c for c,mask in enumerate(chart[1:])}};blank=7;row=[]
    for target in targets:
        assert target!=blank;row.append(board[target]);board[blank]=board[target];board[target]=-1;blank=target
    return row


def tiny():
    rng=random.Random(734);masks=[sum(1<<c for c in t) for t in itertools.combinations(range(5),3)];records=[]
    frames=[a+b for a in itertools.permutations(range(3)) for b in itertools.permutations(range(3,5))]
    window=[('A',5,11,'B',5)]
    for j in range(64):
        chart=[7]+rng.sample(masks[1:],9);targets_a=generated_targets(5,11,rng)
        if j<32:p=list(range(5));targets_b=targets_a[:]
        else:
            p=rng.sample(range(5),5);desired=sum(1<<p[c] for c in range(5) if targets_a[4]>>c&1)
            for _ in range(100):
                prefix=[];blank=7
                for k in range(4):
                    target=rng.choice([m for m in masks if m!=blank]);prefix.append(target);blank=target
                if blank!=desired:break
            else:raise AssertionError('calibration prefix generation cap')
            targets_b=prefix+[desired]+[sum(1<<p[c] for c in range(5) if target>>c&1) for target in targets_a[5:]]
        rows={'A':cipher(chart,targets_a),'B':cipher(chart,targets_b)}
        for legal in (False,True):
            expected=False;frame_witness=None
            for frame in frames:
                decoded,error=physical.replay(chart,rows,frame,[],5,legal)
                if error:continue
                h=decoded['heads'];same=[p[c] for c in h['A'][5]]==h['B'][5]
                if same:
                    assert decoded['words']['A'][5:11]==decoded['words']['B'][5:11]
                    expected=True;frame_witness=frame;break
            built=model.build(rows,p,5,window,chart,legal=legal)
            with Solver(name='g4',bootstrap_with=built['clauses']) as solver:
                got=solver.solve();assert got==expected,(j,legal,expected)
                if got:
                    value=solver.get_model();newchart,actions,head=model.decode(built,value)
                    decoded,error=physical.replay(newchart,rows,head,window,5,legal);assert error is None
                    assert [p[c] for c in decoded['heads']['A'][5]]==decoded['heads']['B'][5]
            if frame_witness is not None:
                value=model.complete_assignment(built,chart,[p],list(frame_witness));signed=set(value)
                assert all(any(lit in signed for lit in c) for c in built['clauses'])
            records.append({'fixture':j,'rows':rows,'chart':chart,'last':p,'legal':legal,'expected':expected,'frame_witness':frame_witness,
                            'variables':built['top'],'clauses':len(built['clauses'])})
    return records


def main():
    small=tiny();(HERE/'tiny.json').write_text(json.dumps(small,indent=2)+'\n');print('tiny',len(small),'SAT',sum(c['expected'] for c in small),flush=True)
    sourcepath=ROOT/'experiments/moving_triple_blank/sources.json';sources=json.loads(sourcepath.read_text());knownpath=ROOT/'experiments/triple_action_cnf/supplied.json';known=json.loads(knownpath.read_text());records=[]
    for j,s in enumerate(sources):
        p=known[j];actions=[p['actions'][i] for i in (0,2,3)];head=[p['rename'][str(c)] for c in range(9)]
        built=model.build(s['panels'],actions[-1]);value=model.complete_assignment(built,p['chart'],actions,head);signed=set(value)
        assert all(any(lit in signed for lit in c) for c in built['clauses'])
        decoded,error=physical.replay(p['chart'],s['panels'],head,built['windows']);assert error is None
        moves=physical.allowed(9);assert decoded['words']=={panel:[moves[c] for c in word] for panel,word in s['inputs'].items()}
        # Native supplied primary binding, not unknown-key recovery.
        units=[[built['q'][x][built['masks'].index(mask)]] for x,mask in enumerate(p['chart'])]
        units.extend([built['positions'][c][i]] for i,c in enumerate(head))
        with Solver(name='g4',bootstrap_with=built['clauses']+units) as solver:assert solver.solve()
        records.append({'source':j,'chart':p['chart'],'actions':actions,'head':head,'variables':built['top'],'clauses':len(built['clauses']),
                        'cnf_sha256':hashlib.sha256(base.dimacs(built)).hexdigest(),'assignment_sha256':hashlib.sha256(json.dumps(value).encode()).hexdigest()})
        print('known full source',j,'PASS',built['top'],len(built['clauses']),flush=True)
    # The N733 chart must not survive even with move legality relaxed.
    witness=ROOT/'experiments/incremental_triple_words/actual_case007_t32_ctx1.model.json.witness.json';w=json.loads(witness.read_text());corpus=json.loads((ROOT/'data/corpus.json').read_text())['full']
    built=model.build(corpus,w['actions'][3],fixed_chart=w['chart'],legal=False)
    with Solver(name='g4',bootstrap_with=built['clauses']) as solver:assert not solver.solve()
    print('old actual chart rejected by entry orders PASS',flush=True)
    paths=[sourcepath,knownpath,witness,ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'base.py',HERE/'logic.py',HERE/'model.py',HERE/'physical.py',Path(__file__),HERE/'tiny.json',HERE/'logic_preflight.json']
    out={'status':'PASS','tiny_cases':len(small),'tiny_sat':sum(c['expected'] for c in small),'known_sources':records,
         'old_chart_entry_infeasible':True,'hashes':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths}}
    (HERE/'preflight.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':main()
