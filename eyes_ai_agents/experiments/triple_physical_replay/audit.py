import hashlib
import itertools
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
WINDOWS=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]
FRAMES=[a+b for a in itertools.permutations(range(3)) for b in itertools.permutations(range(3,9))]
ALL=(1<<4320)-1
FORBIDDEN={(0,1,2),(0,1,3),(0,3,4),(3,4,5)}


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def literal_replay(chart,rows,frame,stored=None):
    initial={7:-1,**{mask:c for c,mask in enumerate(chart[1:])}};words={}
    for name,row in rows.items():
        board=initial.copy();head=list(frame);word=[];blank=7
        for c in row:
            target=next(mask for mask,tile in board.items() if tile==c)
            positions=tuple(i for i,card in enumerate(head) if target&(1<<card));assert positions!=(0,1,2)
            selected=[head[i] for i in positions];head=selected+[card for i,card in enumerate(head) if i not in positions]
            assert sum(1<<card for card in head[:3])==target
            board[blank]=c;board[target]=-1;blank=target;word.append(positions)
        # Forward and reverse explicitly in mask-keyed storage.
        fresh=initial.copy();order=list(frame);hole=7
        for expected,p in zip(row,word):
            selected=[order[i] for i in p];order=selected+[c for i,c in enumerate(order) if i not in p]
            address=sum(1<<c for c in order[:3]);assert fresh[address]==expected
            fresh[hole]=expected;fresh[address]=-1;hole=address
        for expected,p in zip(reversed(row),reversed(word)):
            slots=list(p)+[i for i in range(9) if i not in p];previous=[None]*9
            for i,slot in enumerate(slots):previous[slot]=order[i]
            address=sum(1<<c for c in previous[:3]);assert fresh[hole]==-1 and fresh[address]==expected
            fresh[hole]=expected;fresh[address]=-1;order=previous;hole=address
        assert fresh==initial and order==list(frame) and hole==7;words[name]=word
    if stored is not None:assert {name:[list(p) for p in row] for name,row in words.items()}==stored
    return words


def history_check(chart,rows,record):
    needed={name:set() for name in rows}
    for a,s,e,b,t in WINDOWS:needed[a].update(range(s,e));needed[b].update(range(t,t+e-s))
    partitions={};global_legal=ALL
    for name,row in rows.items():
        history=[() for _ in range(9)];location=list(range(1,84));blank=0;legal=ALL;steps=[];universal=[];hconv=None;sconv=None;counts=[]
        for t,c in enumerate(row):
            heads={}
            if len(set(history))==9:
                heads[tuple(sorted(range(9),key=lambda card:history[card],reverse=True))]=ALL
            else:
                for index,frame in enumerate(FRAMES):
                    head=tuple(sorted(frame,key=lambda card:history[card],reverse=True));heads[head]=heads.get(head,0)|(1<<index)
            counts.append(len(heads));target_slot=location[c];target=chart[target_slot];commands={};cell_legal=0
            for head,frames in heads.items():
                assert sum(1<<card for card in head[:3])==chart[blank]
                p=tuple(i for i,card in enumerate(head) if target>>card&1);assert p!=(0,1,2)
                commands[p]=commands.get(p,0)|frames
                if p not in FORBIDDEN:cell_legal|=frames
            if t in needed[name]:partitions[name,t]=commands
            legal&=cell_legal;steps.append(cell_legal.bit_count())
            if not cell_legal:universal.append(t)
            location[c]=blank;blank=target_slot;history=[(int(target>>card&1),)+h for card,h in enumerate(history)]
            if sconv is None and len(set(history))==9:sconv=t+1
            # Derive whether every restricted initial head gives the same sort.
            if hconv is None:
                unique={tuple(sorted(frame,key=lambda card:history[card],reverse=True)) for frame in FRAMES}
                if len(unique)==1:hconv=t+1
        final={tuple(sorted(frame,key=lambda card:history[card],reverse=True)) for frame in FRAMES};counts.append(len(final))
        expected={'head_group_counts':counts,'legal80_mask':hex(legal),'legal80_step_counts':steps,'universal_forbidden_cells':universal,
                  's9_history_convergence_after_steps':sconv,'common_frame_convergence_after_steps':hconv}
        assert expected==record['panels'][name];global_legal&=legal
    word_masks=[]
    for j,(a,s,e,b,t) in enumerate(WINDOWS):
        masks=[];whole=ALL
        for k in range(e-s):
            left,right=partitions[a,s+k],partitions[b,t+k]
            same=0
            for p,frames in left.items():same|=frames&right.get(p,0)
            masks.append(same);whole&=same
        suffix=ALL;counts=[0]*(e-s+1);counts[-1]=4320
        for k in reversed(range(e-s)):suffix&=masks[k];counts[k]=suffix.bit_count()
        expected={'word':j,'compatible_frame_mask':hex(whole),'equal_cell_frame_counts':[m.bit_count() for m in masks],
                  'suffix_frame_counts_by_trim':counts,'first_nonempty_suffix_trim':next((k for k in range(e-s) if counts[k]),None)}
        assert expected==record['words'][j];word_masks.append(whole)
    retained=word_masks[0]&word_masks[2]&word_masks[3]
    assert record['all80legal_frame_mask']==hex(global_legal)
    assert record['retained83_word_frame_mask']==hex(retained) and record['valid80_frame_mask']==hex(retained&global_legal)
    assert record['valid80_frames']==(retained&global_legal).bit_count() and record['relaxed83_retained_word_frames']==retained.bit_count()


def main():
    result=json.loads((HERE/'result.json').read_text());assert result['complete']
    for p,h in result['hashes'].items():assert sha(ROOT/p)==h
    checks=sum(math.factorial(n)*sum(math.comb(n,3)**k for k in range(4)) for n in (4,5));assert checks==result['tiny']['head_word_checks']==135360
    # Independently verify newest-first ordering by the last differing target.
    pair_checks=0;distinct=0
    for n in (4,5):
        targets=list(itertools.combinations(range(n),3))
        for size in range(4):
            for word in itertools.product(targets,repeat=size):
                keys=[tuple(int(c in target) for target in reversed(word)) for c in range(n)]
                if len(set(keys))==n:distinct+=1
                for a,b in itertools.combinations(range(n),2):
                    recent=next((target for target in reversed(word) if (a in target)!=(b in target)),None)
                    assert (keys[a]==keys[b])==(recent is None)
                    if recent is not None:assert (keys[a]>keys[b])==(a in recent)
                    pair_checks+=1
    assert distinct==result['tiny']['distinct_history_words']
    corpus=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,corpus.values()))==1036
    sources=json.loads((ROOT/'experiments/moving_triple_blank/sources.json').read_text());known=json.loads((ROOT/'experiments/triple_action_cnf/supplied.json').read_text())
    allowed=[p for p in itertools.combinations(range(9),3) if p not in FORBIDDEN]
    summaries=[]
    for i,r in enumerate(result['results']):
        rows=corpus if i==0 else sources[i-1]['panels'];history_check(r['chart'],rows,r)
        literal_replay(r['chart'],rows,tuple(range(9)),r['literal_identity_commands'])
        if i:
            frame=tuple(known[i-1]['rename'][str(c)] for c in range(9));index=FRAMES.index(frame)
            assert index==r['true_frame_index'] and int(r['valid80_frame_mask'],16)&(1<<index)
            word=literal_replay(r['chart'],rows,frame);assert word=={name:[allowed[c] for c in values] for name,values in sources[i-1]['inputs'].items()}
        if r['valid80_frames']:
            index=r['verified_frame_index'];assert int(r['valid80_frame_mask'],16)&(1<<index)
            word=literal_replay(r['chart'],rows,FRAMES[index],r['verified_commands']);assert all(p in allowed for values in word.values() for p in values)
        summaries.append({'name':r['name'],'valid80_frames':r['valid80_frames'],'retained83_word_frames':r['relaxed83_retained_word_frames'],
                          's9_convergence':{name:p['s9_history_convergence_after_steps'] for name,p in r['panels'].items()},
                          'word_first_nonempty_suffix_trims':[w['first_nonempty_suffix_trim'] for w in r['words']]})
    out={'status':'PASS','frame_orders_checked_per_dataset':4320,'literal_full_cells':1036*3,'tiny_head_word_cases':checks,
         'independent_history_pair_checks':pair_checks,'results':summaries,'actual_chart_rejected':result['results'][0]['valid80_frames']==0,
         'result_sha256':sha(HERE/'result.json'),'auditor_sha256':sha(Path(__file__))}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))


if __name__=='__main__':main()
