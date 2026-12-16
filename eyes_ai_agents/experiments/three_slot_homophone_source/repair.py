import itertools
import json
import sys
from pathlib import Path

from run import CORPUS, HERE, PRIOR, ROOT, sha


local_runner=sys.modules.pop('run')
sys.path.insert(0,str(PRIOR))
try:
    from replay import IDs, solve
finally:
    sys.path.pop(0)
    sys.modules['run']=local_runner


def splits(text):
    for c in dict.fromkeys(text):
        hits=[t for t,v in enumerate(text) if v==c]
        for m in range(1,len(hits)):
            for head in itertools.combinations(hits[1:],m):
                word=IDs([(symbol,t in head) for t,symbol in enumerate(text)])
                yield c,head,word


def main():
    from run import BASE
    data=CORPUS.read_bytes()
    ct=json.loads(data)
    assert sum(map(len,ct['full'].values()))==1036
    past=(PRIOR/'cert.json').read_bytes()
    known=json.loads(past)
    a,b=known['reduced']
    assert (a,b)==(6,26) and known['direct']['status']=='INFEASIBLE'
    book=ROOT/BASE['BOOKS']['kjv']
    source=dict(BASE['profiles'](BASE['body'](book.read_bytes())))['visible']
    text=source[2541053+a:2541053+b]
    row=ct['full']['E5'][a:b]
    output=dict(corpus_sha256=sha(data),code_sha256=sha(Path(__file__).read_bytes()),
                cert_sha256=sha(past),source_sha256=sha(book.read_bytes()),
                exact_builder_sha256=sha((PRIOR/'replay.py').read_bytes()),
                interval=[a,b],text_sha256=sha(text.encode()),cases=[])
    opts=sorted(splits(text),key=lambda item:(len(item[1]),item[1],item[0]))
    output['candidate_count']=len(opts)
    assert len({tuple(p) for _,_,p in opts})==len(opts)
    for symbol,positions,word in opts:
        if not BASE['returns'](row):
            raise AssertionError('Missing repeat obligations')
        weak_support=all(any(word[t] in (word[x],word[y]) for t in range(x+1,y)) for x,y in BASE['returns'](row))
        if not weak_support:
            result=dict(status='ENDPOINT')
        else:
            log=HERE/f'repair_{len(output["cases"])}.log'
            result=solve(word,row,41,10,16,log)
            result['log']=log.name
        result.update(character=symbol,raw_sites=[x+a for x in positions],word=word)
        output['cases'].append(result)
        (HERE/'repair.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
        print(result['character'],result['raw_sites'],result['status'],flush=True)
        if 'recipe' in result:
            break


if __name__=='__main__':
    main()
