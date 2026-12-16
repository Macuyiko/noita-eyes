import json
import sys
from pathlib import Path

from local import BASE, CORPUS, HERE
sys.path.insert(0,str(BASE/'three_slot_common_opening'))
from audit import digest, encode, load, read, transports
from exact_continuous import solve_centre


def main():
    corpus,corpus_hash=load(CORPUS)
    original,original_hash=load(HERE/'result.json')
    isolate,isolate_hash=load(HERE/'isolate.json')
    source,_=load(BASE/'three_slot_common_opening'/'result.json')
    assert original['corpus_sha256']==isolate['corpus_sha256']==source['corpus_sha256']==corpus_hash
    assert isolate['parent_sha256']==original_hash
    assert sum(map(len,corpus['full'].values()))==1036
    chart=source['chart']
    moves=transports(chart)
    opening=original['opening']
    target=[corpus['full'][n][1:] for n in ('E1','W1','E2')]
    control=next(c for c in original['cases'] if c['label']=='plant_52')
    assert [encode(w,control['deck'],moves) for w in control['heads']]==[r[:52] for r in original['plant']['rows']]
    hint=next(c['deck'] for c in isolate['cases'] if c['label']=='isolated_eyes_52')
    report=dict(corpus_sha256=corpus_hash,parent_sha256=original_hash,isolate_sha256=isolate_hash,
                code_sha256=digest(Path(__file__).read_bytes()),cases=[])

    def fit(third,budget):
        label=f'third_{third}'
        sample=[target[0][:52],target[1][:52],target[2][:third]]
        q=solve_centre(sample,chart,24,budget,16,HERE/(label+'.log'),hint,
                       opening=opening,runs=((28,49),))
        q.update(label=label,depths=list(map(len,sample)),budget=budget,
                 prefix_sha256=digest(json.dumps(sample).encode()))
        if 'deck' in q:
            root,words=q['deck'],q['heads']
            assert all(w[:24]==opening for w in words)
            assert words[0][28:49]==words[1][28:49]
            assert [encode(w,root,moves) for w in words]==sample
            q['deck_sha256']=digest(bytes(root))
            q['frozen_body_lengths']=[len(read(row,root,moves)[0]) for row in target]
        report['cases'].append(q)
        (HERE/'third.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
        print(label,q['status'],q['seconds'],q.get('frozen_body_lengths'),flush=True)
        return q

    initial=fit(52,90)
    if 'deck' not in initial:
        early=fit(25,45)
        if 'deck' in early and initial['status']=='INFEASIBLE':
            hint=early['deck']
            fit(40,60)


if __name__=='__main__':
    main()
