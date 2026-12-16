"""Exact given-bank order completion by set counts; no native solver."""
import hashlib
import importlib.util
import time
from pathlib import Path

_path=Path(__file__).resolve().parent.parent/'bank_tokens/tokens.py'
_spec=importlib.util.spec_from_file_location('n86_frozen_tokens',_path)
T=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(T)


def compile_problem(rows,n,H,left,cap,alignments,allow_center):
    assert 0<=H<n and H not in left and len(set(left))==len(left)
    banks=[set(left),set(range(n))-{H}-set(left)]
    masks=[sum(1<<b for b in bank) for bank in banks]
    offset=[];events=[];at=0;identity=False;forced=[0,0]
    for row in rows:
        offset.append(at)
        values=T.selected_tokens(row,H,n);patterns=T.masks(values)
        for p in patterns:
            b=p['token']
            if b is None:
                identity=True;events.append({'token':None,'side':-1,'rank':0,'first':False,'mask':0})
                continue
            side=0 if b in banks[0] else 1
            rank=None
            if not p['first']:
                rank=1+(p['mask']&masks[side]).bit_count();forced[side]|=1<<rank
            events.append({'token':b,'side':side,'rank':rank,'first':p['first'],'mask':p['mask']&masks[side]})
        at+=len(row)
    parent=list(range(at))
    def find(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    for a,s,b,t,length in alignments:
        assert 0<=s and 0<=t and s+length<=len(rows[a]) and t+length<=len(rows[b])
        for j in range(length):
            x,y=find(offset[a]+s+j),find(offset[b]+t+j);parent[max(x,y)]=min(x,y)
    groups={}
    for i in range(at):groups.setdefault(find(i),[]).append(i)
    first={b:[] for bank in banks for b in bank};values=[];contradiction=None
    if identity and not allow_center:contradiction='FORBIDDEN_CENTER_SELECTION'
    for members in groups.values():
        sides={events[i]['side'] for i in members}
        known={events[i]['rank'] for i in members if events[i]['rank'] is not None}
        if len(sides)>1 or len(known)>1:contradiction='INCONSISTENT_EVENT_CLASS'
        cls=-1
        if len(members)>1 and any(events[i]['first'] for i in members):
            cls=len(values);values.append(next(iter(known)) if known else 0)
        for i in members:
            e=events[i]
            if e['first']:first[e['token']].append((e['mask'],cls))
    if sum(x.bit_count() for x in forced)+int(identity)>cap:contradiction='FORCED_PALETTE_OVER_CAP'
    return banks,masks,first,tuple(values),forced,int(identity),contradiction


def solve(rows,n,H,left,cap,alignments=(),allow_center=False,budget=2000000,wall=120):
    started=time.monotonic();tests=0;hits=0;failures=set();digest=hashlib.sha256();orders=[[],[]];found=None
    if budget==0:return {'status':'UNKNOWN','reason':'CANDIDATE_BUDGET','tests':0,'key':None,'elapsed':time.monotonic()-started}
    banks,masks,first,initial_values,palettes,identity,contradiction=compile_problem(rows,n,H,left,cap,alignments,allow_center)
    bank_order=sorted([0,1],key=lambda j:(-len(banks[j]),j))
    if contradiction:return {'status':'UNSAT','reason':contradiction,'tests':0,'key':None,'elapsed':time.monotonic()-started}
    deadline=started+wall;reason=None
    def dfs(stage,assigned,palette,values):
        nonlocal tests,hits,found,reason
        if stage==2:
            k=len(banks[0]);deck=orders[0][::-1]+[H]+orders[1]
            active=[k-r for r in range(1,n) if palette[0]>>r&1]+[k+r for r in range(1,n) if palette[1]>>r&1]
            if identity:active.append(k)
            found={'deck':deck,'depth':k,'active':sorted(active)}
            return 'SAT'
        side=bank_order[stage]
        if assigned[side]==masks[side]:return dfs(stage+1,assigned,palette,values)
        state=(assigned[0],assigned[1],palette[0],palette[1],values)
        if state in failures:hits+=1;return 'UNSAT'
        options=[]
        for b in sorted(banks[side]):
            if assigned[side]>>b&1:continue
            if tests>=budget:reason='CANDIDATE_BUDGET';return 'UNKNOWN'
            if time.monotonic()>=deadline:reason='WALL_LIMIT';return 'UNKNOWN'
            tests+=1;required=0;newvalues=list(values);valid=True
            for prior,cls in first[b]:
                r=1+(assigned[side]|prior).bit_count();required|=1<<r
                if cls>=0:
                    if newvalues[cls] and newvalues[cls]!=r:valid=False;break
                    newvalues[cls]=r
            expanded=palette[side]|required
            if expanded.bit_count()+palette[1-side].bit_count()+identity>cap:valid=False
            digest.update(bytes([side,b,int(valid)]));digest.update(assigned[side].to_bytes((n+7)//8,'little'));digest.update(expanded.to_bytes((n+7)//8,'little'))
            if valid:options.append(((expanded^palette[side]).bit_count(),-len(first[b]),b,expanded,tuple(newvalues)))
        options.sort()
        for _,__,b,expanded,newvalues in options:
            nextassigned=list(assigned);nextassigned[side]|=1<<b
            nextpalette=list(palette);nextpalette[side]=expanded
            orders[side].append(b)
            status=dfs(stage,tuple(nextassigned),tuple(nextpalette),newvalues)
            orders[side].pop()
            if status!='UNSAT':return status
        if len(failures)<50000:failures.add(state)
        return 'UNSAT'
    status=dfs(0,(0,0),tuple(palettes),initial_values)
    if found:
        slots=[]
        for row in rows:
            deck=list(found['deck']);selected=[]
            for c in row:
                p=deck.index(c);selected.append(p);deck.pop(p);deck.insert(found['depth'],c)
            assert set(selected)<=set(found['active'])
            if not allow_center:assert found['depth'] not in selected
            slots.append(selected)
        assert all(slots[a][s:s+length]==slots[b][t:t+length] for a,s,b,t,length in alignments)
        assert len(found['active'])<=cap
        found['prefix_slots']=slots
    return {'status':status,'reason':reason,'tests':tests,'budget':budget,'wall_limit':wall,'key':found,
            'cache_hits':hits,'failed_cache_entries':len(failures),'ordered_evaluation_sha256':digest.hexdigest(),
            'elapsed':time.monotonic()-started,'native_calls':0}
