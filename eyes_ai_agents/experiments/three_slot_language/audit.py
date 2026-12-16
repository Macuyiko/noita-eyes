import itertools
import json
import math
import runpy
from collections import Counter, defaultdict
from pathlib import Path

from gauge import chart_shape, complete_domains
from run import ANCHORS, CORPUS, FIT, HERE, K, LANG, ROOT, TIES, controls, sha


SCALAR_PATH=ROOT/'experiments/homophonic_language/check.py'
SCALAR=runpy.run_path(str(SCALAR_PATH))['ScalarModel']


def decode(words,key,alphabet):
    return [''.join(alphabet[key['map'][perm[u]]] for u in word)
            for word,perm in zip(words,key['perm'])]


def partition(rows):
    return [r[:2*len(r)//3] for r in rows],[r[2*len(r)//3:] for r in rows]


def equality_shape(row):
    labels=list(dict.fromkeys(row))
    return [labels.index(x) for x in row]


def leaf_groups(chart):
    by_parent=defaultdict(list)
    for u,s in enumerate(chart):
        if set((2*u+1,2*u+2)).isdisjoint(chart):
            by_parent[s].append(u)
    return [values for values in by_parent.values() if len(values)>1]


def perm_check(perm,words,names,leaves):
    assert len(perm)==len(words)
    for name,word,p in zip(names,words,perm):
        assert sorted(p)==list(range(K)) and {p[u] for u in word}==set(word)
        if name in ANCHORS:
            assert p==list(range(K))
        for u,v in enumerate(p):
            assert u==v or any(u in g and v in g for g in leaves)


def replay(chart,root,word,perm):
    assert sorted(root)==list(range(83))
    conversion={0:0}
    for a,b in enumerate(perm):
        conversion[2*a+1],conversion[2*a+2]=2*b+1,2*b+2
        assert chart[b]==([0]+[x for p in perm for x in (2*p+1,2*p+2)])[chart[a]]
    deck=[None]*83
    for a,b in conversion.items():
        deck[b]=root[a]
    result=[]
    for old in word:
        u=perm[old]
        h,t,z=2*u+1,2*u+2,chart[u]
        result.append(deck[h])
        update=deck.copy()
        for a,b in zip((h,t,z),(t,z,h)):
            update[b]=deck[a]
        deck=update
    return result


def same_score(x,y):
    for c in ('total','markov','monogram_prior','per_character'):
        assert math.isclose(x[c],y[c],abs_tol=1e-7)
    assert all(x[c]==y[c] for c in ('chars','windows'))


def check_language(records,names,chart,leaves,words,decks,observed):
    reports=[]
    tested=0
    for mi,mode in enumerate(records):
        model=SCALAR(mode['mode'])
        assert model.normalized_sha256==mode['source_sha256']
        collection=[]
        planted=[]
        for case in mode['cases']:
            kind,index=case['kind'],case['index']
            if kind=='plant':
                src=case['source']
                data=src['words']
                assert len({u for r in data for u in r})==37
                perm_check(src['permutations'],data,names,leaves)
                assert [replay(chart,d,w,m) for d,w,m in zip(src['decks'],data,src['permutations'])]==src['ciphertext']
                assert src['plain']==[[src['truth'][p[u]] for u in w] for p,w in zip(src['permutations'],data)]
                true=''.join(model.alphabet[l] for row in src['plain'] for l in row)
                start=8*len(model.text)//10+3000*index
                assert start==src['source_start']
                text=list(model.text[start:start+1036])
                offsets=dict(zip(names,itertools.accumulate([0,*list(map(len,words))[:-1]])))
                for a,i,b,j,length in TIES:
                    start_i,start_j=offsets[a]+i,offsets[b]+j
                    text[start_j:start_j+length]=text[start_i:start_i+length]
                assert ''.join(text)==true
            elif kind=='eyes':
                data=words
            else:
                data=controls(words,names,leaves,1200400+index)
                assert all(set(a)==set(b) and equality_shape(a)==equality_shape(b) for a,b in zip(data,words))
                assert all(data[i]==words[i] for i,p in enumerate(names) if p in ANCHORS)
            chunks=dict(zip(names,data))
            for a,i,b,j,length in TIES:
                assert chunks[a][i:i+length]==chunks[b][j:j+length]
            assert case['proposals']==2000000 and len(case['restarts'])==8
            expected_seed=1209000+1000*mi+32*index if kind=='plant' else 1205000+1000*mi+32*index
            for restart,key in enumerate(case['restarts']):
                assert key['seed']==expected_seed+restart and 0<=key['accepted']<=250000
                perm_check(key['perm'],data,names,leaves)
                assert len(key['map'])==K and all(0<=v<len(model.alphabet) for v in key['map'])
                train=partition(decode(data,key,model.alphabet))[0]
                same_score(model.score(train),key['training'])
                tested+=1
            winner=max(range(8),key=lambda i:(case['restarts'][i]['training']['total'],-i))
            assert winner==case['chosen']
            key=case['restarts'][winner]
            frozen=decode(data,key,model.alphabet)
            assert frozen==[''.join(model.alphabet[c] for c in row) for row in case['frozen']]
            reserve=partition(frozen)[1]
            same_score(model.score(reserve),case['reserve'])
            if kind=='plant':
                truth=[''.join(model.alphabet[c] for c in row) for row in src['plain']]
                relevant=partition(truth)[1]
                correct=sum(a==b for x,y in zip(relevant,reserve) for a,b in zip(x,y))
                assert case['reserve_correct']==correct and case['reserve_total']==sum(map(len,relevant))==348
                planted.append(correct)
            if kind=='eyes':
                assert [replay(chart,d,w,p) for d,w,p in zip(decks,words,key['perm'])]==observed
                moved=dict(zip(names,[[p[u] for u in w] for p,w in zip(key['perm'],words)]))
                assert all(moved[a][i:i+n]==moved[b][j:j+n] for a,i,b,j,n in TIES)
            collection.append(dict(kind=kind,index=index,reserve=case['reserve']['per_character']))
        passed=min(planted)>=0.9*348
        assert mode['passed']==passed and len(collection)==(7 if passed else 2)
        reports.append(dict(mode=mode['mode'],planted_correct=planted,passed=passed,cases=collection))
    return dict(modes=reports,restarts=tested)


def classes(edges,words,perm):
    universe={u for row in words for u in row}
    graph={u:set() for u in universe}
    for p,q,i in edges:
        u,v=perm[p][words[p][i]],perm[q][words[q][i]]
        graph[u].add(v)
        graph[v].add(u)
    result=[]
    while universe:
        root=min(universe)
        stack=[root]
        region=set()
        while stack:
            v=stack.pop()
            if v not in region:
                region.add(v)
                stack.extend(graph[v]-region)
        universe-=region
        result.append(sorted(region))
    return result


def panel_choices(p,name,word,leaves,sites,labels):
    mutable=[]
    if name not in ANCHORS:
        mutable=[tuple(sorted(set(word)&set(grp))) for grp in leaves]
    signatures=set()
    for mapping in itertools.product(*(itertools.permutations(g) for g in mutable)):
        change={u:v for source,target in zip(mutable,mapping) for u,v in zip(source,target)}
        signatures.add(tuple(labels[change.get(word[t],word[t])] for t in sites[p]))
    return sorted(signatures)


def keep_partition(edges,words,names,leaves,groups):
    labels={u:j for j,g in enumerate(groups) for u in g}
    positions=[sorted({t for p,q,t in edges if i in (p,q)}) for i in range(len(words))]
    domains=[panel_choices(i,name,w,leaves,positions,labels) for i,(name,w) in enumerate(zip(names,words))]
    base=[len(row) for row in domains]
    links=defaultdict(list)
    for p,q,t in edges:
        links[p,q].append((positions[p].index(t),positions[q].index(t)))

    def propagate(domains):
        while True:
            progress=False
            for (p,q),where in links.items():
                i,j=zip(*where)
                consist={tuple(v[a] for a in i) for v in domains[p]} & {tuple(v[b] for b in j) for v in domains[q]}
                if not consist:
                    return False,[p,q]
                x=[v for v in domains[p] if tuple(v[a] for a in i) in consist]
                y=[v for v in domains[q] if tuple(v[b] for b in j) in consist]
                progress |= len(x)!=len(domains[p]) or len(y)!=len(domains[q])
                domains[p],domains[q]=x,y
            if not progress:
                return True,None

    calls=0
    failure=None
    def search(assignments):
        nonlocal calls,failure
        calls+=1
        ok,reason=propagate(assignments)
        if not ok:
            failure=reason
            return False
        unknown=[p for p,choices in enumerate(assignments) if len(choices)>1]
        if not unknown:
            return True
        p=min(unknown,key=lambda q:len(assignments[q]))
        for option in assignments[p]:
            new=assignments[:]
            new[p]=[option]
            if search(new):
                return True
        return False
    possible=search(domains)
    return dict(upper_achievable=possible,initial_options=base,search_calls=calls,last_conflict=failure)


def mass_floor(parts,words,padded,names,leaves):
    sizes=[]
    for comp in parts:
        members=set(comp)
        mass=0
        for w,expanded,name in zip(words,padded,names):
            counts=Counter(w)
            allowed=set(expanded)
            movable=[sorted(allowed.intersection(g)) for g in leaves] if name not in ANCHORS else []
            in_motion={u for g in movable for u in g}
            mass+=sum(counts[u] for u in members-in_motion)
            for g in movable:
                involved=len(members.intersection(g))
                mass+=sum(sorted(counts[u] for u in g)[:involved])
        sizes.append(mass)
    index=max(range(len(parts)),key=lambda i:sizes[i])
    return dict(guaranteed_cells=sizes[index],mandatory_codes=parts[index])


def check_prefix(records,names,chart,leaves,words,decks,rows,padded=None):
    out=[]
    domain=words if padded is None else padded
    full=set()
    for p,q in itertools.combinations(range(len(rows)),2):
        stop=next((t for t in range(1,min(len(rows[p]),len(rows[q]))) if rows[p][t]!=rows[q][t]),min(len(rows[p]),len(rows[q])))
        full.update((p,q,t) for t in range(1,stop))
    for row in records:
        edges=[tuple(r) for r in row['edges']]
        if row['name']=='openings':
            assert set(edges)==full
        elif row['name']=='fixed_openings':
            assert set(edges)=={(p,q,t) for p,q,t in full if names[p] in ANCHORS and names[q] in ANCHORS}
        else:
            assert len(set(edges)-full)==23 and full.issubset(edges)
        assert all(rows[p][t]==rows[q][t] for p,q,t in edges)
        fixed=[{u for u in w if name in ANCHORS or all(u not in g or len(set(w)&set(g))<2 for g in leaves)}
               for name,w in zip(names,domain)]
        anchors=[(p,q,t) for p,q,t in edges if words[p][t] in fixed[p] and words[q][t] in fixed[q]]
        identity=[list(range(K)) for _ in names]
        floor=classes(anchors,domain,identity)
        assert len(floor)==row['fixed_upper'] and len(anchors)==row['fixed_edge_count']
        evidence=(HERE/row['log']).read_bytes()
        assert sha(evidence)==row['log_sha256']
        upper=keep_partition(edges,domain,names,leaves,floor)
        proven=len(floor)-int(not upper['upper_achievable'])
        perm_check(row['permutation'],domain,names,leaves)
        assert [replay(chart,d,w,p) for d,w,p in zip(decks,words,row['permutation'])]==rows
        got=classes(edges,domain,row['permutation'])
        assert got==row['components'] and len(got)==proven==int(row['objective'])
        occurrence={p[u] for w,p in zip(words,row['permutation']) for u in w}
        assert sum(bool(set(g)&occurrence) for g in got)==proven
        if padded is not None:
            assert len(occurrence)==row['actual_used_actors'] and row['actual_meanings']==proven
        out.append(dict(name=row['name'],upper_from_fixed=len(floor),exact=proven,
                        largest_class=max(map(len,got)),finite_proof=upper,
                        guaranteed=mass_floor(floor,words,domain,names,leaves)))
    return out


def main():
    raw=CORPUS.read_bytes()
    ct=json.loads(raw)
    names=ct['names']
    observed=[ct['full'][n] for n in names]
    assert sum(map(len,observed))==1036
    fit=FIT.read_bytes()
    base=json.loads(fit)
    chart=base['recipe']
    leaves=leaf_groups(chart)
    words=[base['panels'][n]['word'] for n in names]
    decks=[base['panels'][n]['deck'] for n in names]
    language=(HERE/'result.json').read_bytes()
    prefix=(HERE/'prefix.json').read_bytes()
    broad=(HERE/'gauge.json').read_bytes()
    records,pref=json.loads(language),json.loads(prefix)
    gauge=json.loads(broad)
    assert records['corpus_sha256']==pref['corpus_sha256']==gauge['corpus_sha256']==sha(raw)
    assert records['witness_sha256']==pref['witness_sha256']==gauge['witness_sha256']==sha(fit)
    assert records['language_sha256']==sha(LANG.read_bytes()) and records['leaf_groups']==leaves
    assert records['code_sha256']==sha((HERE/'run.py').read_bytes())
    assert pref['code_sha256']==sha((HERE/'prefix.py').read_bytes())
    assert gauge['code_sha256']==sha((HERE/'gauge.py').read_bytes()) and gauge['prefix_sha256']==sha(prefix)
    sym,order=chart_shape(chart)
    assert gauge['symmetries']==sym and gauge['order']==order==10080
    boundaries={case['name']:case['edges'] for case in pref['cases']}
    expanded=[dict(item,edges=boundaries[item['name']]) for item in gauge['cases']]
    audit=dict(status='PASS',corpus_sha256=sha(raw),code_sha256=sha(Path(__file__).read_bytes()),
               checker_sha256=sha(SCALAR_PATH.read_bytes()),
               sources={'result':sha(language),'prefix':sha(prefix),'gauge':sha(broad)},
               language=check_language(records['cases'],names,chart,leaves,words,decks,observed),
               prefix=check_prefix(pref['cases'],names,chart,leaves,words,decks,observed),
               gauge=check_prefix(expanded,names,chart,leaves,words,decks,observed,complete_domains(words,names,leaves)))
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n',encoding='utf-8')
    print('PASS',audit['language']['restarts'],audit['prefix'])


if __name__=='__main__':
    main()
