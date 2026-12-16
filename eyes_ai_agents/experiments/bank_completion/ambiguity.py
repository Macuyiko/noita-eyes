"""Post-freeze certificate for the first returned compatible nonoriginal key."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
ALIGN=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34)]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def decode_pair(first,second,k,row,pair):
    a=list(first);b=list(second);s=[];t=[];changes=[];coalescence=None
    first_hit=next(i for i,c in enumerate(row) if c in pair)
    for i,c in enumerate(row):
        x=a.index(c);y=b.index(c);s.append(x);t.append(y)
        if x!=y:changes.append(i)
        a.pop(x);a.insert(k,c);b.pop(y);b.insert(k,c)
        if i==first_hit:assert a==b;coalescence=i
        if i>=first_hit:assert a==b
    assert changes==[first_hit]
    return s,t,changes,coalescence


def main():
    source=ROOT/'experiments/aligned_interior/results/plant_1.json'
    returned=HERE/'results/N81plant1_HB/result.json'
    c=json.loads(source.read_text());r=json.loads(returned.read_text())
    truth=c['key'];key=r['fit']['key']
    assert r['mode']=='HB' and r['evaluation']['prefix_replay'] and not r['evaluation']['completion_gate']
    assert truth['depth']==key['depth']==34 and truth['active']==key['active'] and len(key['active'])==26
    assert {0,82}<=set(key['active'])
    different=[i for i in range(83) if truth['deck'][i]!=key['deck'][i]]
    assert len(different)==2 and different[1]==different[0]+1 and different[0]>key['depth']
    x,y=different;swapped=list(truth['deck']);swapped[x],swapped[y]=swapped[y],swapped[x]
    assert swapped==key['deck'];pair=[truth['deck'][x],truth['deck'][y]]
    decode={p:i for i,p in enumerate(truth['letter_slots'])}
    original=[];alternative=[];records=[]
    for name,row,truth_slots in zip(NAMES,c['rows'],c['slots']):
        a,b,changes,coalescence=decode_pair(truth['deck'],key['deck'],key['depth'],row,pair)
        assert a==truth_slots and set(a)<=set(key['active']) and set(b)<=set(key['active'])
        assert all(i<len(row)-10 for i in changes)
        original.append([decode[p] for p in a]);alternative.append([decode[p] for p in b])
        records.append({'panel':name,'changed_positions':changes,'coalescence_after_position':coalescence,
                        'original_slots':a,'alternative_slots':b})
    assert original==c['plain']
    for a,s,b,t,n in ALIGN:
        assert original[a][s:s+n]==original[b][t:t+n]
        assert alternative[a][s:s+n]==alternative[b][t:t+n]
    vertices=[(i,t) for i,row in enumerate(c['rows']) for t in range(len(row))]
    parent={v:v for v in vertices}
    def find(v):
        while parent[v]!=v:parent[v]=parent[parent[v]];v=parent[v]
        return v
    for a,s,b,t,n in ALIGN:
        for j in range(n):
            u,v=find((a,s+j)),find((b,t+j));parent[max(u,v)]=min(u,v)
    components=len({find(v) for v in vertices});assert components==937
    changed=sum(a!=b for x,y in zip(original,alternative) for a,b in zip(x,y));assert changed==9
    report={'scope':'Post-fit mathematical ambiguity witness on exposed N81IIDcopy plant, NOTNoita plaintext/key.',
            'source_sha256':sha(source),'returned_fit_sha256':sha(returned),'script_sha256':sha(__file__),
            'original_key':truth,'alternative_key':key,'same_center_and_bank_membership':True,
            'same_active_slots_and_letter_mapping':True,'swapped_initial_positions':different,'swapped_raw_cards':pair,
            'changed_plaintext_cells':changed,'frozen_suffix_slot_accuracy':[90,90],
            'records':records,'alternative_plaintext_ids':alternative,'component_count':components,
            'equal_IID_copy_likelihood':{'numerator':1,'denominator_base':26,'denominator_exponent':components},
            'equal_key_prior_conditional_on_given_center_banks':True,'first_SATkey_not_reselected':True,
            'meaning_claim':False,'solution_claim':False}
    with (HERE/'results/ambiguity.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
    print('CERTIFIED two adjacent initial positions',different,'sameS26/H/banks;9prefix differences;all90suffix slots same;equal IIDcopy likelihood26^-937.')


if __name__=='__main__':main()
