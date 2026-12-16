import json
import random
import re
from pathlib import Path

from run import CORPUS, HERE, digest


def physical(deck,head,anchor,n):
    # Send every old slot directly to its new one.
    after = [None]*n
    for slot,label in enumerate(deck):
        dest = anchor if slot==head else head if slot==anchor else slot
        after[(dest+1)%n] = label
    return after


def trace(deck,row,policy):
    states,heads,bits = [list(deck)],[],[]
    for c in row:
        h = states[-1].index(c)
        p = policy[h]
        states.append(physical(states[-1],h,p,len(deck)))
        heads.append(h)
        bits.append(p)
    return states,heads,bits


def planted_stages(local,coords,ct,seed):
    # Rebuild the synthetic prefix from the permutation inverse without using the runner.
    rng = random.Random(seed)
    policy = {int(h):v for h,v in local['policy'].items()}
    free = sorted(set(range(83))-{1,2}-set(policy))
    for h in rng.sample(free,37-len(policy)):
        policy[h] = rng.randrange(2)
    deck = local['root']
    pre = []
    for _ in range(coords[0][3]-coords[0][2]):
        h = rng.choice(sorted(policy))
        a = policy[h]
        inverse = [deck[((a if s==h else h if s==a else s)+1)%83] for s in range(83)]
        pre.append(inverse[h])
        deck = inverse
    pre.reverse()
    assert trace(deck,pre,policy)[0][-1]==local['root']
    post = []
    deck = local['joined']
    for _ in range(coords[-1][3]-coords[-1][2]):
        h = rng.choice(sorted(policy))
        post.append(deck[h])
        deck = physical(deck,h,policy[h],83)
    return [(pre,None)] + from_corpus(coords[1:-1],ct) + [(post,None)]


def from_corpus(coords,ct):
    return [(ct[a][s:e],None if b is None else ct[b][s:e]) for a,b,s,e in coords]


def main():
    data = CORPUS.read_bytes()
    ct = json.loads(data)['full']
    assert sum(map(len,ct.values()))==1036
    checked = {}
    source = {}
    for f,py in [('result.json','run.py'),('joint.json','joint.py')]:
        raw = (HERE/f).read_bytes()
        receipt = json.loads(raw)
        assert receipt['corpus_sha256']==digest(data)
        assert receipt['code_sha256']==digest((HERE/py).read_bytes())
        if f=='joint.json':
            assert receipt['original_result_sha256']==source['result.json']
        source[f] = digest(raw)
        cases = {record['case']:record for record in receipt['cases']}
        for name,record in cases.items():
            log = (HERE/(name+'.log')).read_bytes()
            assert record['log_sha256']==digest(log)
            text = log.decode()
            opened = re.search(r'Starting search at ([\d.]+)s with 16 workers',text)
            assert re.search(r'^status: '+record['status']+r'\s*$',text,re.M)
            coords = record['coordinates']
            rows = from_corpus(coords,ct)
            if name.endswith('_plant'):
                local = cases[name.removesuffix('_plant')+'_local']
                rows = planted_stages(local,coords,ct,12400+int('_ee_' in name))
            if 'stage_sha256' in record:
                assert record['stage_sha256']==digest(json.dumps(rows).encode())
            row = dict(status=record['status'],start_seconds=float(opened.group(1)) if opened else None,
                       joins=[])
            if 'root' in record:
                root = record['root']
                policy = {int(h):v for h,v in record['policy'].items()}
                assert sorted(root)==list(range(83)) and len(policy)<=37 and not {1,2}&policy.keys()
                assert set(policy.values())<={0,1}
                for (l,r),(a,b,start,end) in zip(rows,coords):
                    left,lh,la = trace(root,l,policy)
                    if r is not None:
                        right,rh,ra = trace(root,r,policy)
                        assert left[-1]==right[-1]
                        merged = [i for i,(x,y,x0,y0) in enumerate(zip(left[1:],right[1:],left,right))
                                  if x==y and x0!=y0]
                        assert merged
                        detail = dict(exits=[start+i+1 for i in merged],reads=[])
                        for i in merged:
                            if l[i]==r[i]:
                                assert lh[i]!=rh[i] and la[i]==ra[i]
                            detail['reads'].append(dict(raw=start+i,labels=[l[i],r[i]],
                                                        heads=[lh[i],rh[i]],anchors=[la[i],ra[i]]))
                        row['joins'].append(detail)
                    root = left[-1]
                assert root==record['joined']
                if 'common_replayed' in record:
                    l,r,_,exit_at = coords[-1]
                    good = 0
                    for a,b in zip(ct[l][exit_at:],ct[r][exit_at:]):
                        if a!=b or (h:=root.index(a)) not in policy:
                            break
                        root = physical(root,h,policy[h],83)
                        good+=1
                    assert good==record['common_replayed']
            checked[name]=row
    for name in ('first_ew','second_ew','first_ee','second_ee'):
        assert checked[name+'_0']['status']=='INFEASIBLE'
        assert checked[name+'_1']['status']=='OPTIMAL'
        reads = checked[name+'_1']['joins'][0]['reads']
        assert reads[-1]['labels'][0]==reads[-1]['labels'][1]
    previous = (HERE.parent/'anchor_key_extension'/'fine.json').read_bytes()
    previous_suite = json.loads(previous)
    assert previous_suite['corpus_sha256']==digest(data)
    fit = next(c for c in previous_suite['cases'] if c['kind']=='eyes' and c['depth']==44)
    assert fit['best']==0
    candidate = fit['restarts'][fit['selected']]
    trace_by_name = {name:trace(candidate['root'],row[1:45],candidate['policy'])
                     for name,row in ct.items()}
    heads = {h for _,seq,_ in trace_by_name.values() for h in seq}
    assert len(heads)==37 and not {1,2}&heads
    fitted = {}
    for label,a,b,end in [('first_ew','E1','W1',29),('second_ew','E1','W1',37),
                          ('first_ee','E4','E5',25),('second_ee','E4','E5',29)]:
        lp,lh,_ = trace_by_name[a]
        rp,rh,_ = trace_by_name[b]
        summary = []
        i = end
        while i<45 and ct[a][i]==ct[b][i]:
            assert lh[i-1] not in (1,2) and rh[i-1] not in (1,2)
            distance = sum(x!=y for x,y in zip(lp[i],rp[i]))
            summary.append(dict(raw=i,distance_after=distance,same_head=lh[i-1]==rh[i-1]))
            i+=1
        fitted[label]=summary
    output = dict(status='PASS',checked=checked,sources=source,
                  prior_fit=dict(sha256=digest(previous),summaries=fitted),
                  code_sha256=digest(Path(__file__).read_bytes()),corpus_sha256=digest(data))
    (HERE/'audit.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
    print('PASS',len(checked),'cases')


if __name__=='__main__':
    main()
