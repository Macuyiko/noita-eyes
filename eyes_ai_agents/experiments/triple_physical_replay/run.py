import hashlib
import itertools
import json
from pathlib import Path
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
WINDOWS=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]
RETAIN=[0,2,3]
TRIPLES=list(itertools.combinations(range(9),3))
MASKS=[sum(1<<c for c in t) for t in TRIPLES]
ALLOWED=[p for p in TRIPLES if p not in ((0,1,2),(0,1,3),(0,3,4),(3,4,5))]
FRAMES=[front+tail for front in itertools.permutations(range(3)) for tail in itertools.permutations(range(3,9))]
ALL=(1<<4320)-1


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def tiny():
    checks=0;distinct=0
    for n in (4,5):
        targets=list(itertools.combinations(range(n),3))
        for size in range(4):
            for word in itertools.product(targets,repeat=size):
                history=[0]*n
                for step,target in enumerate(word):
                    history=[h+(int(c in target)<<step) for c,h in enumerate(history)]
                final=set()
                for initial in itertools.permutations(range(n)):
                    head=list(initial)
                    for target in word:head=[c for c in head if c in target]+[c for c in head if c not in target]
                    assert head==sorted(initial,key=lambda c:history[c],reverse=True);final.add(tuple(head));checks+=1
                if len(set(history))==n:assert len(final)==1;distinct+=1
    return {'head_word_checks':checks,'distinct_history_words':distinct}


def targets(chart,row):
    board=[-1]+list(range(83));blank=0;out=[]
    for c in row:
        target=board.index(c);out.append((chart[blank],chart[target]));board[blank],board[target]=board[target],board[blank];blank=target
    return out


def literal(chart,rows,head0):
    initial=[-1]*84
    for c,mask in enumerate(chart[1:]):initial[MASKS.index(mask)]=c
    words={}
    for name,row in rows.items():
        board=initial[:];head=list(head0);word=[]
        for c in row:
            target=TRIPLES[board.index(c)];p=tuple(i for i,card in enumerate(head) if card in target);assert p!=(0,1,2);word.append(p)
            before=TRIPLES.index(tuple(sorted(head[:3])));order=list(p)+[i for i in range(9) if i not in p];head=[head[i] for i in order]
            after=TRIPLES.index(tuple(sorted(head[:3])));assert board[after]==c;board[before],board[after]=board[after],board[before]
        # Reverse the complete state path.
        for p,c in zip(reversed(word),reversed(row)):
            order=list(p)+[i for i in range(9) if i not in p];prior=[None]*9
            for i,j in enumerate(order):prior[j]=head[i]
            after=TRIPLES.index(tuple(sorted(head[:3])));before=TRIPLES.index(tuple(sorted(prior[:3])))
            assert board[after]==-1 and board[before]==c;board[before],board[after]=board[after],board[before];head=prior
        assert board==initial and head==list(head0)
        # Forward encryption with no ciphertext-directed lookup.
        board=initial[:];head=list(head0);output=[]
        for p in word:
            before=TRIPLES.index(tuple(sorted(head[:3])));head=[head[i] for i in list(p)+[i for i in range(9) if i not in p]]
            after=TRIPLES.index(tuple(sorted(head[:3])));output.append(board[after]);board[before],board[after]=board[after],board[before]
        assert output==row;words[name]=word
    return words


def evaluate(name,chart,rows,true_head=None,true_inputs=None):
    started=time.monotonic();assert sorted(chart)==sorted(MASKS) and chart[0]==7
    needed={panel:set() for panel in rows}
    for a,s,e,b,t in WINDOWS:needed[a].update(range(s,e));needed[b].update(range(t,t+e-s))
    panels={};partitions={};global_legal=ALL
    for panel,row in rows.items():
        states={h:1<<i for i,h in enumerate(FRAMES)};legal=ALL;counts=[len(states)];history=[0]*9;s9convergence=None;hconvergence=None;universal=[];steps=[]
        for t,(before,target) in enumerate(targets(chart,row)):
            assert time.monotonic()-started<60
            following={};commands={};cell_legal=0
            for head,frame_mask in states.items():
                assert sum(1<<c for c in head[:3])==before
                p=tuple(i for i,c in enumerate(head) if target>>c&1);assert p!=(0,1,2)
                commands[p]=commands.get(p,0)|frame_mask
                if p in ALLOWED:cell_legal|=frame_mask
                updated=tuple(head[i] for i in list(p)+[i for i in range(9) if i not in p]);following[updated]=following.get(updated,0)|frame_mask
            if t in needed[panel]:partitions[panel,t]=commands
            legal&=cell_legal;steps.append(cell_legal.bit_count())
            if cell_legal==0:universal.append(t)
            states=following;counts.append(len(states));history=[h+(((target>>c)&1)<<t) for c,h in enumerate(history)]
            if s9convergence is None and len(set(history))==9:s9convergence=t+1
            if hconvergence is None and len(states)==1:hconvergence=t+1
        panels[panel]={'head_group_counts':counts,'legal80_mask':hex(legal),'legal80_step_counts':steps,'universal_forbidden_cells':universal,
                       's9_history_convergence_after_steps':s9convergence,'common_frame_convergence_after_steps':hconvergence}
        global_legal&=legal
    word_masks=[];word_records=[]
    for j,(a,s,e,b,t) in enumerate(WINDOWS):
        cell_masks=[];mask=ALL
        for k in range(e-s):
            left,right=partitions[a,s+k],partitions[b,t+k];equal=0
            for p,frames in left.items():equal|=frames&right.get(p,0)
            mask&=equal;cell_masks.append(equal)
        suffix=ALL;trims=[0]*(e-s+1);trims[-1]=4320
        for k in reversed(range(e-s)):suffix&=cell_masks[k];trims[k]=suffix.bit_count()
        word_masks.append(mask);word_records.append({'word':j,'compatible_frame_mask':hex(mask),'equal_cell_frame_counts':[m.bit_count() for m in cell_masks],
                                                   'suffix_frame_counts_by_trim':trims,'first_nonempty_suffix_trim':next((k for k in range(e-s) if trims[k]),None)})
    retained=ALL
    for j in RETAIN:retained&=word_masks[j]
    valid=retained&global_legal
    identity_words=literal(chart,rows,tuple(range(9)))
    out={'name':name,'chart':chart,'panels':panels,'words':word_records,'retained_words':RETAIN,'all80legal_frame_mask':hex(global_legal),
         'retained83_word_frame_mask':hex(retained),'valid80_frame_mask':hex(valid),'valid80_frames':valid.bit_count(),
         'relaxed83_retained_word_frames':retained.bit_count(),'literal_identity_commands':{p:[list(c) for c in word] for p,word in identity_words.items()},
         'seconds':time.monotonic()-started}
    if true_head is not None:
        index=FRAMES.index(tuple(true_head));assert (valid>>index)&1
        known=literal(chart,rows,true_head);assert known=={p:[ALLOWED[c] for c in word] for p,word in true_inputs.items()}
        out['true_frame_index']=index
    if valid:
        index=(valid&-valid).bit_length()-1;word=literal(chart,rows,FRAMES[index]);assert all(p in ALLOWED for row in word.values() for p in row)
        for j in RETAIN:
            a,s,e,b,t=WINDOWS[j];assert word[a][s:e]==word[b][t:t+e-s]
        out['verified_frame_index']=index;out['verified_commands']={p:[list(c) for c in w] for p,w in word.items()}
    return out


def main():
    started=time.monotonic();small=tiny()
    witness=ROOT/'experiments/incremental_triple_words/actual_case007_t32_ctx1.model.json.witness.json';w=json.loads(witness.read_text())
    nativepath=ROOT/'experiments/incremental_triple_words/actual_case007_t32.json';native=json.loads(nativepath.read_text());entry=next(e for e in native['attempts'] if e['context']==1 and e['status']=='SAT')
    modelpath=ROOT/'experiments/incremental_triple_words'/entry['model_path'];assert sha(modelpath)==entry['model_sha256'];signed=set(json.loads(modelpath.read_text()))
    chart=[]
    for x in range(84):
        chosen=[i for i in range(84) if 1+x*84+i in signed];assert len(chosen)==1;chart.append(MASKS[chosen[0]])
    assert chart==w['chart']
    corpuspath=ROOT/'data/corpus.json';corpus=json.loads(corpuspath.read_text())['full'];assert sum(map(len,corpus.values()))==1036
    sourcepath=ROOT/'experiments/moving_triple_blank/sources.json';sources=json.loads(sourcepath.read_text());knownpath=ROOT/'experiments/triple_action_cnf/supplied.json';known=json.loads(knownpath.read_text())
    results=[evaluate('actual',chart,corpus)]
    for i,s in enumerate(sources):
        head=[known[i]['rename'][str(c)] for c in range(9)];results.append(evaluate(f'source_{i}',known[i]['chart'],s['panels'],head,s['inputs']))
    paths=[corpuspath,witness,nativepath,modelpath,sourcepath,knownpath,HERE/'PLAN.md',Path(__file__)]
    out={'complete':True,'tiny':small,'results':results,'seconds':time.monotonic()-started,
         'hashes':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths}}
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')
    print('tiny',small)
    for r in results:print(r['name'],'80frames',r['valid80_frames'],'83retained_frames',r['relaxed83_retained_word_frames'],'wordframes',[int(x['compatible_frame_mask'],16).bit_count() for x in r['words']],flush=True)


if __name__=='__main__':main()
