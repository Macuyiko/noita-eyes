import time

class Limit(Exception): pass
class Found(Exception):
    def __init__(self,q,s): self.q=q;self.s=s

def image(lengths,p,t):
    start=0
    for size in lengths:
        if p<start+size:return start+(p-start+t)%size
        start+=size
    raise AssertionError('bad slot')

def patterns(times,lengths):
    return [[sum(1<<p for p in {image(lengths,slot,t) for t in ts}) for slot in range(sum(lengths))] for ts in times]

def ranks(mask):
    while mask:
        bit=mask&-mask;yield bit.bit_length()-1;mask-=bit

def branch_ranks(domain,used,lengths):
    start=0;seen_empty=set()
    for size in lengths:
        cm=((1<<size)-1)<<start
        if used&cm:
            yield from ranks(domain&cm)
        elif size not in seen_empty:
            if domain>>start&1:yield start
            seen_empty.add(size)
        start+=size

def matching(domains):
    owners={}
    for root in sorted(domains,key=lambda c:(domains[c].bit_count(),c)):
        left=set();right=set()
        def augment(c):
            if c in left:return False
            left.add(c)
            for p in ranks(domains[c]):
                if p in right:continue
                right.add(p)
                if p not in owners or augment(owners[p]):owners[p]=c;return True
            return False
        if not augment(root):return None,dict(tokens=sorted(left),slots=sorted(right))
    return owners,None

def search(times,lengths,cap,limits):
    m=sum(lengths);assert len(times)==m and lengths==sorted(lengths) and min(lengths)>=1
    pats=patterns(times,lengths);q=[-1]*m;memo={};nodes=[];states=tests=hits=hallcalls=hallfails=0;began=time.monotonic()
    def tick():
        nonlocal tests
        if tests>=limits['tests']:raise Limit('PATTERN_TEST_CAP')
        tests+=1
    def dfs(remaining,used,support):
        nonlocal states,hits,hallcalls,hallfails
        state=(remaining,used,support)
        if state in memo:hits+=1;return memo[state]
        if states>=limits['states']:raise Limit('STATE_CAP')
        if time.monotonic()-began>=limits['seconds']:raise Limit('SOFT_TIME')
        states+=1
        if not remaining:raise Found(q[:],support)
        domains={};unused=((1<<m)-1)^used;kind='branch';witness=None;c=None
        for x in ranks(remaining):
            domain=0
            for p in ranks(unused):
                tick()
                if (support|pats[x][p]).bit_count()<=cap:domain|=1<<p
            domains[x]=domain
            if not domain:kind='empty';c=x;break
        if kind=='branch':
            hallcalls+=1;_,witness=matching(domains)
            if witness is not None:kind='hall';hallfails+=1
        children=[]
        if kind=='branch':
            c=min(domains,key=lambda x:(domains[x].bit_count(),-len(times[x]),x))
            allowed=list(branch_ranks(domains[c],used,lengths))
            allowed.sort(key=lambda p:((support|pats[c][p]).bit_count(),p))
            for p in allowed:
                q[c]=p;child=dfs(remaining^(1<<c),used|(1<<p),support|pats[c][p]);children.append([p,child])
            q[c]=-1
        node=dict(remaining=hex(remaining),used=hex(used),support=hex(support),kind=kind,token=c,children=children)
        if witness is not None:node['hall']=witness
        nodes.append(node);memo[state]=len(nodes)-1;return len(nodes)-1
    result=dict(root=None)
    try: result.update(status='UNSAT',root=dfs((1<<m)-1,0,0))
    except Found as f:result.update(status='SAT',q=f.q,support=[p for p in range(m) if f.s>>p&1])
    except Limit as e:result.update(status='UNKNOWN',limit=str(e))
    result.update(states=states,tests=tests,memo_hits=hits,hall_calls=hallcalls,hall_failures=hallfails,seconds=time.monotonic()-began,nodes=nodes)
    return result
