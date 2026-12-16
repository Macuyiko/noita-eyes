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
    local,local_hash=load(HERE/'local.json')
    chart_record,_=load(BASE/'three_slot_common_opening'/'result.json')
    assert original['corpus_sha256']==local['corpus_sha256']==corpus_hash
    assert sum(map(len,corpus['full'].values()))==1036
    assert local['parent_sha256']==original_hash
    chart=chart_record['chart']
    moves=transports(chart)
    opening=original['opening']
    rows=dict(plant=original['plant']['rows'][:2],
              eyes=[corpus['full'][k][1:] for k in ('E1','W1')])
    hints={case['label'][6:]:case['deck'] for case in local['cases'] if 'deck' in case}
    assert set(hints)==set(rows)
    report=dict(corpus_sha256=corpus_hash,parent_sha256=original_hash,local_sha256=local_hash,
                code_sha256=digest(Path(__file__).read_bytes()),cases=[])
    for depth in (49,52):
        for kind,data in rows.items():
            label=f'isolated_{kind}_{depth}'
            sample=[row[:depth] for row in data]
            q=solve_centre(sample,chart,24,65,16,HERE/(label+'.log'),hints[kind],
                          opening=opening,runs=((28,49),))
            q.update(label=label,kind=kind,depth=depth,budget=65,
                     prefix_sha256=digest(json.dumps(sample).encode()))
            if 'deck' in q:
                deck,words=q['deck'],q['heads']
                assert all(w[:24]==opening for w in words)
                assert words[0][28:49]==words[1][28:49]
                assert [encode(w,deck,moves) for w in words]==sample
                q['deck_sha256']=digest(bytes(deck))
                q['frozen_body_lengths']=[len(read(row,deck,moves)[0]) for row in data]
                hints[kind]=deck
            report['cases'].append(q)
            (HERE/'isolate.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
            print(label,q['status'],q['seconds'],q.get('frozen_body_lengths'),flush=True)
            if 'deck' not in q:
                return


if __name__=='__main__':
    main()
