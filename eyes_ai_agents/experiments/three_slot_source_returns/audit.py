import collections
import json
import random
import re
from pathlib import Path

import numpy as np
from numba import njit

from cert import direct
from run import BOOKS, CORPUS, HERE, ROOT, arrays, body, profiles, sha


@njit(cache=True)
def exhaustive(values,n,edges):
    result=np.empty(len(values)-n+1,np.int32)
    filled=0
    for at in range(len(values)-n+1):
        passed=True
        for a,b in edges:
            same=False
            for t in range(a+1,b):
                value=values[at+t]
                if value==values[at+a] or value==values[at+b]:
                    same=True
                    break
            if not same:
                passed=False
                break
        if passed:
            result[filled]=at
            filled+=1
    return result[:filled]


@njit(cache=True)
def compare_period(v,length,raw):
    hist=np.zeros(31,np.int64)
    for start in range(len(v)-length+1):
        total=0
        for a in range(start+41-raw,start+71-raw):
            total+=v[a]==v[a+35]
        hist[total]+=1
    return hist


def endpoints(row):
    group=collections.defaultdict(list)
    for pos,card in enumerate(row):
        group[card].append(pos)
    edges=[(a,b) for locations in group.values() for a,b in zip(locations,locations[1:])]
    return sorted(edges,key=lambda p:(p[1]-p[0],p[0]))


def labels(word):
    ids=list(dict.fromkeys(word))
    return [ids.index(x) for x in word]


def components(plain,cipher):
    adj=collections.defaultdict(set)
    for u,y in zip(plain,cipher):
        a,b=(0,u),(1,y)
        adj[a].add(b)
        adj[b].add(a)
    comp=[]
    while adj:
        node,_=next(iter(adj.items()))
        todo=[node]
        count=0
        while todo:
            p=todo.pop()
            if p not in adj:
                continue
            todo.extend(adj.pop(p))
            count+=p[0]
        comp.append(count)
    return len(set(plain))>=sum(c//2 for c in comp) and len(set(cipher))<=3*len(set(plain))


def literal(recipe,deck,word):
    assert sorted(deck)==list(range(len(deck)))
    for i in range(len(recipe)):
        visited=set()
        while recipe[i]:
            assert i not in visited
            visited.add(i)
            i=(recipe[i]-1)//2
    state=list(deck)
    out=[]
    for u in word:
        h,t,z=2*u+1,2*u+2,recipe[u]
        out.append(state[h])
        dst=state.copy()
        for a,b in ((h,t),(t,z),(z,h)):
            dst[b]=state[a]
        state=dst
    return out


def offset_hash(values):
    return sha(np.asarray(values,dtype='<i4').tobytes())


def random_theorem_check():
    rng=random.Random(1198002)
    tested=0
    for _ in range(64):
        recipe=[rng.randrange(2*u+1) for u in range(41)]
        deck=rng.sample(range(83),83)
        word=rng.choices(range(rng.randrange(3,42)),k=128)
        out=literal(recipe,deck,word)
        assert components(word,out)
        for start,end in endpoints(out):
            assert {word[start],word[end]}.intersection(word[start+1:end])
            tested+=1
    return tested


def main():
    corpus=CORPUS.read_bytes()
    ct=json.loads(corpus)
    assert sum(map(len,ct['full'].values()))==1036
    code_hash=sha(Path(__file__).read_bytes())
    paths={item:(HERE/(item+'.json')).read_bytes() for item in ('result','replay','local','cert')}
    items={item:json.loads(raw) for item,raw in paths.items()}
    for name,script in [('result','run'),('replay','replay'),('local','local'),('cert','cert')]:
        assert items[name]['corpus_sha256']==sha(corpus)
        assert items[name]['code_sha256']==sha((HERE/(script+'.py')).read_bytes())
    assert items['replay']['source_scan_sha256']==items['local']['source_sha256']==sha(paths['result'])
    assert items['cert']['exact_sha256']==sha(paths['replay'])
    old=ROOT/'experiments/three_slot_local_words/result.json'
    doc=json.loads(old.read_bytes())
    assert items['result']['motif_sha256']==sha(old.read_bytes())
    key_path=ROOT/'experiments/three_slot_joint_partition/all_93.json'
    key_file=key_path.read_bytes()
    key=json.loads(key_file)
    assert items['result']['witness_sha256']==items['replay']['positive_sha256']==items['local']['positive_sha256']==sha(key_file)
    for panel,entry in key['panels'].items():
        assert literal(key['recipe'],entry['deck'],entry['word'])==ct['full'][panel]
    assert len(items['result']['controls'])==18
    total=0
    options=[]
    passed_h1=0
    h1_exact_max=0
    empty_frames=0
    best_after_returns=0
    mixed_book={r:{name:0 for name in ct['names']} for r in (0,1,3)}
    for row in items['result']['cases']:
        name,kind=row['book'],row['profile']
        raw=(ROOT/BOOKS[name]).read_bytes()
        txt=dict(profiles(body(raw)))[kind]
        array,size=arrays(txt)
        assert sha(raw)==row['source_sha256'] and sha(txt.encode())==row['normalized_sha256']
        assert len(array)==row['chars'] and row['alphabet']==size
        for frame in row['frames']:
            skip=frame['raw']
            compatible=0
            for panel,rec in frame['panels'].items():
                observed=ct['full'][panel][skip:]
                n=len(observed)
                starts=len(txt)-n+1
                assert starts==rec['eligible']
                total+=starts
                candidates=exhaustive(array,n,np.array(endpoints(observed),np.int32))
                for nm,expected in [('after_returns',candidates)]:
                    assert rec[nm]['n']==len(expected) and rec[nm]['sha']==offset_hash(expected)
                    assert rec[nm]['first']==expected[:8].tolist()
                compatible+=bool(len(candidates))
                mixed_book[skip][panel]+=len(candidates)
                exact=[]
                for off in candidates:
                    for keyw,item in doc['motifs'].items():
                        windows=[at-skip for p,at in item['windows'] if p==panel and at>=skip]
                        if not all(''.join(map(str,labels(txt[off+at:off+at+6]))) in item['witnesses'] for at in windows):
                            break
                    else:
                        exact.append(int(off))
                assert rec['after_exact_motifs']['n']==len(exact) and rec['after_exact_motifs']['sha']==offset_hash(exact)
                physical=[off for off in exact if components(txt[off:off+n],observed)]
                assert rec['after_capacity']['n']==len(physical) and rec['after_capacity']['sha']==offset_hash(physical)
                options.extend((name,kind,skip,panel,c) for c in physical)
                if panel=='E2':
                    counts=compare_period(array,n,skip)
                    high=np.flatnonzero(counts)[-1]
                    assert int(high)==rec['h1_max'] and counts[high]==rec['h1_max_ties']
                    assert counts[30]==rec['h1_exact_all']
                    h1_exact_max=max(h1_exact_max,int(counts[30]))
                    matched=[sum(txt[off+k-skip]==txt[off+k-skip+35] for k in range(41,71)) for off in candidates]
                    assert rec['h1_exact_after_returns']['n']==matched.count(30)
                    passed_h1+=matched.count(30)
                    best_after_returns=max(best_after_returns,max(matched,default=0))
            assert compatible<9
            empty_frames+=1

    assert options==[('kjv','visible',1,'E5',2541054),('kjv','visible',3,'E5',2541056)]
    assert passed_h1==0
    source_text=dict(profiles(body((ROOT/BOOKS['kjv']).read_bytes())))['visible']
    absolute=2541053
    for item in items['replay']['cases']:
        status=item['status']
        path=HERE/(item['label']+'.log')
        raw=path.read_bytes()
        assert item['log_sha256']==sha(raw) and re.search(r'^status: '+status+r'\s*$',raw.decode(),re.M)
        data=ct['full']['E5'][item['raw']:]
        if item['kind']=='plant':
            assert item['word']==labels(key['panels']['E5']['word'][item['raw']:])
            assert literal(item['recipe'],item['deck'],item['word'])==data
        else:
            at=absolute+item['raw']
            assert item['source_offset']==at and item['word']==labels(source_text[at:at+len(data)])
            assert status=='INFEASIBLE'
    summary=items['cert']
    a,b=summary['reduced']
    for case in summary['queries']:
        assert case['word']==labels(source_text[absolute+case['start']:absolute+case['stop']])
        if 'deck' in case:
            observed=ct['full']['E5'][case['start']:case['stop']]
            assert literal(case['recipe'],case['deck'],case['word'])==observed
    root=next(c for c in summary['queries'] if (c['start'],c['stop'])==(a,b))
    assert root['status']==summary['direct']['status']=='INFEASIBLE'
    assert direct(root['word'],ct['full']['E5'][a:b])['status']=='INFEASIBLE'
    assert summary['left_trim']==summary['right_trim']=='OPTIMAL'
    for case in items['local']['cases']:
        start,stop=case['start'],case['stop']
        word=key['panels']['E5']['word'][start:stop] if case['kind']=='control' else source_text[absolute+start:absolute+stop]
        assert case['input_pattern']==labels(word) and case['cipher_pattern']==labels(ct['full']['E5'][start:stop])
    facts=dict(status='PASS',code_sha256=code_hash,sources={k:sha(v) for k,v in paths.items()},
               checked_source_placements=total,source_profiles_and_frames=empty_frames,
               no_coverage_across_books=mixed_book,exact_input_locations=options,
               passed_h1=passed_h1,h1_exact_max=h1_exact_max,h1_best_with_returns=best_after_returns,
               local_passes=len(items['local']['cases']),minimal_core=[a,b],synthetic_returns=random_theorem_check())
    (HERE/'audit.json').write_text(json.dumps(facts,indent=2)+'\n',encoding='utf-8')
    print('PASS',total,best_after_returns,[a,b],facts['synthetic_returns'])


if __name__=='__main__':
    main()
