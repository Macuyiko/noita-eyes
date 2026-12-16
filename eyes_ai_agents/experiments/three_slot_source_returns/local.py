import json
import runpy
from pathlib import Path

from run import BOOKS, CORPUS, HERE, ROOT, body, profiles, returns, sha


def main():
    old=ROOT/'experiments/three_slot_local_words/run.py'
    toolbox=runpy.run_path(str(old))
    norm,charts,encrypt,embed=[toolbox[x] for x in ('pattern','charts','encrypt','embeds_in_full')]
    data=CORPUS.read_bytes()
    ct=json.loads(data)
    row=ct['full']['E5'][1:]
    assert sum(map(len,ct['full'].values()))==1036
    source=(HERE/'result.json').read_bytes()
    book=next(x for x in json.loads(source)['cases'] if x['book']=='kjv' and x['profile']=='visible')
    at=next(x for x in book['frames'] if x['raw']==1)['panels']['E5']['after_capacity']['first'][0]
    text=dict(profiles(body((ROOT/BOOKS['kjv']).read_bytes())))['visible']
    assert sha(text.encode())==book['normalized_sha256'] and at==2541054
    fit=(ROOT/'experiments/three_slot_joint_partition/all_93.json').read_bytes()
    true_word=json.loads(fit)['panels']['E5']['word'][1:]
    sample=dict(corpus_sha256=sha(data),code_sha256=sha(Path(__file__).read_bytes()),projector_sha256=sha(old.read_bytes()),
                source_sha256=sha(source),positive_sha256=sha(fit),cases=[])
    for kind,cand in [('control',true_word),('text',text[at:at+len(row)])]:
        for a,b in returns(row):
            if b-a>7:
                continue
            word=norm(cand[a:b+1])
            count=max(word)+1
            if count>5:
                continue
            target=norm(row[a:b+1])
            found=None
            tested=0
            for candidate in charts(count):
                tested+=1
                if encrypt(word,candidate)==target:
                    assert embed(word,candidate)==target
                    found=candidate
                    break
            entry=dict(kind=kind,start=a+1,stop=b+2,input_pattern=word,cipher_pattern=target,
                       tested=tested,key=found)
            sample['cases'].append(entry)
            print(kind,a+1,b+2,word,tested,found,flush=True)
            if kind=='control':
                assert found is not None
            if found is None:
                assert tested>0
                break
    (HERE/'local.json').write_text(json.dumps(sample,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
