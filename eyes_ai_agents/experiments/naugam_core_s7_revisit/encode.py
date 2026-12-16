import collections
import prior_core
from prior_core import HERE,ROOT,sha,digest,verify_clauses,write,decode_model

def blocks(rows):
    result={}
    for length in range(3,max(map(len,rows))):
        grouped=collections.defaultdict(list)
        for i,row in enumerate(rows):
            if len(row)>length:grouped[tuple(row[1:length+1])].append(i)
        for word,panels in sorted(grouped.items()):
            headers={rows[i][0]for i in panels}
            if len(panels)<3 or len(headers)!=len(panels)or headers&set(word):continue
            if len(panels)-len(set(word))+1<2:continue
            result[tuple(panels)]=dict(panels=panels,prefix=list(word))
    return [result[key]for key in sorted(result)]

def nested(c,heads,prefix):
    # heads[step][panel][head]; all positions are post-header input positions.
    m=len(heads[0]);k=len(heads[0][0]);steps=[];seen=set();previous=None
    for vectors,code in zip(heads,prefix):
        main=[c.var()for _ in range(k)];alive=[c.var()for _ in range(m)];c.exactly_one(main);c.clause(*alive)
        deaths=[]
        if previous is None:
            for a in alive:c.clause(a)
        else:
            for a,b in zip(alive,previous):c.clause(-a,b)
            if code in seen:
                for a,b in zip(alive,previous):c.clause(-b,a)
            else:
                deaths=[c.var()for _ in range(m)]
                for dead,a,b in zip(deaths,alive,previous):c.clause(-dead,b);c.clause(-dead,-a);c.clause(dead,-b,a)
                for i,dead in enumerate(deaths):
                    for other in deaths[i+1:]:c.clause(-dead,-other)
        for a,vector in zip(alive,vectors):
            for h,v in enumerate(main):c.clause(-a,-v,vector[h])
        steps.append(dict(main=main,alive=alive,deaths=deaths));previous=alive;seen.add(code)
    return steps

def build(rows,param):
    c,z=prior_core.build(rows,param);z.update(prior_variables=c.n,prior_clauses=len(c.clauses),prior_operations=len(c.ops))
    cores=[]
    for block in blocks(rows):
        heads=[[z['heads'][z['paths'][i][t+1]]for i in block['panels']]for t in range(len(block['prefix']))]
        cores.append(dict(**block,steps=nested(c,heads,block['prefix'])))
    z.update(cores=cores,variables=c.n,clauses=len(c.clauses),operations=c.ops)
    return c,z

def witness(headwords,prefix):
    alive=list(range(len(headwords)));previous=set(alive);result=[];seen=set()
    for t,code in enumerate(prefix):
        counts=collections.Counter(headwords[i][t]for i in alive);main=min(counts,key=lambda h:(-counts[h],h))
        keep=[i for i in alive if headwords[i][t]==main]
        assert len(alive)-len(keep)<=int(t>0 and code not in seen)
        result.append(dict(main=main,alive=keep,deaths=sorted(set(alive)-set(keep))))
        alive=keep;seen.add(code)
    return result

def values(z,key,words):
    old=dict(z,variables=z['prior_variables'],operations=z['operations'][:z['prior_operations']])
    before=prior_core.values(old,key,words);out=bytearray(z['variables']+1);out[:len(before)]=before
    for core in z['cores']:
        chosen=witness([words[i][1:1+len(core['prefix'])]for i in core['panels']],core['prefix'])
        for step,aux in zip(core['steps'],chosen):
            out[step['main'][aux['main']]]=1
            for i,v in enumerate(step['alive']):out[v]=i in aux['alive']
            for i,v in enumerate(step['deaths']):out[v]=i in aux['deaths']
    for kind,y,*args in z['operations'][z['prior_operations']:]:
        if kind=='copy':out[y]=out[args[0]]
        elif kind=='or':out[y]=out[args[0]]|out[args[1]]
        else:raise ValueError(kind)
    return out
