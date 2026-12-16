import itertools
import json
import random
import time
from hashlib import sha256
from pathlib import Path

from ortools.sat.python import cp_model

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def matchings(word,aux):
    sentinel=len(word)+1;n=sentinel+1
    mate=[-1]*n;contact=[-1]*n
    def pair(target,a,b):
        target[a]=b;target[b]=a
    pair(mate,aux,sentinel);pair(contact,aux,word[1])
    for i in range(0,len(word),2):
        pair(mate,word[i],word[i+1])
        pair(contact,word[i],word[i+3] if i+3<len(word) else sentinel)
    return mate,contact

def order(mate,contact,aux):
    sentinel=len(mate)-1;word=[];back=contact[aux];seen=set()
    while back!=sentinel:
        assert back not in seen
        front=mate[back];seen.update((front,back));word.extend((front,back))
        back=contact[front]
    assert len(word)==len(mate)-2 and len(set(word))==len(word)
    return word

def components(mate,contact):
    unseen=set(range(len(mate)));groups=[]
    while unseen:
        todo=[min(unseen)];seen=set(todo)
        while todo:
            a=todo.pop()
            for b in (mate[a],contact[a]):
                if b not in seen:
                    seen.add(b);todo.append(b)
        groups.append(sorted(seen));unseen-=seen
    return groups

def conjugate(contact,a,b):
    def swap(x):
        return b if x==a else a if x==b else x
    return [swap(contact[swap(i)]) for i in range(len(contact))]

def decode(rows,word,aux,end_prefix=False):
    result={};valid=True
    for p,row in rows.items():
        deck=word[:];ranks=[]
        stop=2*len(row)//3 if end_prefix else len(row)
        for t in range(2,stop):
            eye=row[t]
            if eye==aux:
                ranks.append(len(word)//2);continue
            pos=deck.index(eye)
            if pos%2:
                ranks.extend([None]*(stop-t));valid=False;break
            ranks.append(pos//2)
            deck[:pos+2]=reversed(deck[:pos+2])
            assert deck[1]==eye
        result[p]=ranks
    return result,valid

def stages(rows,aux,total,prefix):
    result=[('INITIAL',1,list(range(total)))];initial=None
    for p,row in rows.items():
        if initial is None:
            initial=row[1]
        assert row[1]==initial and initial!=aux
        previous=initial;inverse=list(range(total))
        for t in range(2,2*len(row)//3 if prefix else len(row)):
            c=row[t]
            if c==aux:
                continue
            if c==previous:
                return result,dict(panel=p,raw=t,repeat=c)
            inverse[previous],inverse[c]=inverse[c],inverse[previous]
            result.append((p,t,inverse[:]))
            previous=c
    return result,None

def solve(rows,cards,aux,budget=120):
    began=time.monotonic();total=2*cards+2;sentinel=total-1
    history,repeat=stages(rows,aux,total,True)
    if repeat:
        return dict(status='INFEASIBLE_REPEAT',repeat=repeat,seconds=time.monotonic()-began,trace=[])
    pairs=list(itertools.combinations(range(total),2))
    model=cp_model.CpModel()
    left={p:model.new_bool_var(f'L{p}') for p in pairs}
    right={p:model.new_bool_var(f'K{p}') for p in pairs}
    for i in range(total):
        model.add(sum(v for p,v in left.items() if i in p)==1)
        model.add(sum(v for p,v in right.items() if i in p)==1)
    model.add(left[tuple(sorted((aux,sentinel)))]==1)
    c0=next(iter(rows.values()))[1]
    model.add(right[tuple(sorted((aux,c0)))]==1)
    cuts=set();trace=[];out=dict(status='UNKNOWN',trace=trace)
    for iteration in range(32):
        remaining=budget-(time.monotonic()-began)
        if remaining<=0:
            break
        solver=cp_model.CpSolver();solver.parameters.num_search_workers=1
        solver.parameters.max_time_in_seconds=remaining;solver.parameters.random_seed=620
        status=solver.solve(model)
        item=dict(iteration=iteration,status=solver.status_name(status),seconds=solver.wall_time,
                  conflicts=solver.num_conflicts,branches=solver.num_branches,cuts=[])
        trace.append(item)
        if status==cp_model.INFEASIBLE:
            out['status']='INFEASIBLE';break
        if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):
            break
        mate=[-1]*total;initial=[-1]*total
        for variables,target in ((left,mate),(right,initial)):
            for (a,b),bit in variables.items():
                if solver.value(bit):
                    target[a]=b;target[b]=a
        item.update(mate=mate,initial_contact=initial)
        chosen=[];bad=0
        for panel,t,inverse in history:
            forward=[0]*total
            for i,v in enumerate(inverse):
                forward[v]=i
            contact=[forward[initial[inverse[i]]] for i in range(total)]
            groups=components(mate,contact)
            if len(groups)==1:
                continue
            bad+=1
            for group in groups:
                complement=sorted(set(range(total))-set(group))
                group=min((group,complement),key=lambda x:(len(x),x))
                original=sorted(inverse[i] for i in group)
                key=tuple(group),tuple(original)
                if key in cuts:
                    continue
                cuts.add(key)
                if len(group)==2:
                    model.add(left[tuple(group)]+right[tuple(original)]<=1)
                else:
                    outside=set(range(total))-set(group)
                    before=set(range(total))-set(original)
                    variables=[left[tuple(sorted((a,b)))] for a in group for b in outside]
                    variables +=[right[tuple(sorted((a,b)))] for a in original for b in before]
                    model.add(sum(variables)>=1)
                chosen.append(dict(panel=panel,raw=t,group=group,original_group=original))
                if len(chosen)==128:
                    break
            if len(chosen)==128:
                break
        item['bad_stages_scanned']=bad;item['cuts']=chosen
        if not chosen:
            word=order(mate,initial,aux)
            ranks,valid=decode(rows,word,aux,True)
            assert valid
            out.update(status='COMPATIBLE',word=word,mate=mate,initial_contact=initial,prefix_ranks=ranks)
            break
        if cards>3:
            print('cut iteration',iteration,'added',len(chosen),'total',len(cuts),
                  'elapsed',round(time.monotonic()-began,2),flush=True)
    out['seconds']=time.monotonic()-began
    return out

def brute(rows,cards,aux):
    c0=next(iter(rows.values()))[1]
    for rest in itertools.permutations(x for x in range(2*cards) if x!=c0):
        word=list(rest[:1])+[c0]+list(rest[1:])
        ranks,valid=decode(rows,word,aux,True)
        if valid:
            return word
    return None

def checks():
    transitions=0
    for cards in range(1,4):
        aux=2*cards
        for word0 in itertools.permutations(range(2*cards)):
            word=list(word0);mate,contact=matchings(word,aux)
            assert order(mate,contact,aux)==word and len(components(mate,contact))==1
            for c in range(2*cards):
                if c==word[1]:
                    continue
                updated=conjugate(contact,word[1],c)
                valid=word.index(c)%2==0
                assert (len(components(mate,updated))==1)==valid
                if valid:
                    expected=word[:];pos=word.index(c)
                    expected[:pos+2]=reversed(expected[:pos+2])
                    assert order(mate,updated,aux)==expected
                transitions+=1
    return transitions

def plant(shape):
    rng=random.Random(620000);aux=rng.randrange(83)
    word=[i for i in range(83) if i!=aux];rng.shuffle(word)
    c0=word[1];rows={};plain={}
    for p,model in shape.items():
        deck=word[:];row=[rng.randrange(83),c0];ranks=[]
        marker=rng.randrange(2,len(model))
        for t in range(2,len(model)):
            if t==marker:
                row.append(aux);ranks.append(41)
            else:
                r=rng.randrange(41);row.append(deck[2*r]);ranks.append(r)
                deck[:2*r+2]=reversed(deck[:2*r+2])
        rows[p]=row;plain[p]=ranks
    assert decode(rows,word,aux)==(plain,True)
    fit=solve(rows,41,aux)
    if fit['status']=='COMPATIBLE':
        recovered,valid=decode(rows,fit['word'],aux)
        suffix=[(recovered[p][t-2],plain[p][t-2]) for p,row in rows.items() for t in range(2*len(row)//3,len(row))]
        fit.update(full_valid=valid,suffix_correct=sum(a==b for a,b in suffix),suffix_size=len(suffix))
        fit['recovery_gate']=valid and 10*fit['suffix_correct']>=9*len(suffix)
    else:
        fit['recovery_gate']=False
    return dict(seed=620000,auxiliary=aux,word=word,rows=rows,plain=plain,fit=fit)

def main():
    count=checks();rng=random.Random(620999);tiny=[]
    for _ in range(12):
        rows={f'P{i}':[6,0]+[rng.randrange(7) for _ in range(9)] for i in range(2)}
        expected=brute(rows,3,6)
        fit=solve(rows,3,6)
        assert (fit['status']=='COMPATIBLE')==(expected is not None)
        assert fit['status'] in ('COMPATIBLE','INFEASIBLE','INFEASIBLE_REPEAT')
        tiny.append(dict(rows=rows,expected=expected,fit=fit))
    source=ROOT/'data/corpus.json'
    shape=json.loads(source.read_bytes())['full'];assert sum(map(len,shape.values()))==1036
    physical=plant(shape)
    print('known-aux plant',physical['fit']['status'],round(physical['fit']['seconds'],2),flush=True)
    paths=[source,HERE/'PLAN.md',Path(__file__)]
    output=dict(hashes={str(p.relative_to(ROOT)):digest(p) for p in paths},
                exhaustive_transitions=count,tiny=tiny,plant=physical,actual_fits=0)
    (HERE/'result.json').write_text(json.dumps(output,indent=2)+'\n')

if __name__=='__main__':
    main()
