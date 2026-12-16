import json
from pathlib import Path

from repair import IDs, solve
from run import BASE, CORPUS, HERE, ROOT, sha
from whole import exact


def main():
    data=CORPUS.read_bytes()
    ct=json.loads(data)
    assert sum(map(len,ct['full'].values()))==1036
    whole=(HERE/'whole.json').read_bytes()
    past=json.loads(whole)
    assert past['retained_core'] and {r[0] for r in past['retained_core']}=={' '}
    assert past['full'][0]['kind']=='plant' and past['full'][0]['status']=='UNKNOWN'
    text=dict(BASE['profiles'](BASE['body']((ROOT/BASE['BOOKS']['kjv']).read_bytes())))['visible']
    full=ct['full']['E5']
    prior=json.loads((ROOT/'experiments/three_slot_joint_partition/all_93.json').read_bytes())['panels']['E5']['word']
    report=dict(code_sha256=sha(Path(__file__).read_bytes()),corpus_sha256=sha(data),whole_sha256=sha(whole),
                tested=[],contradiction=None)

    def save():
        (HERE/'fragments.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')

    for length in (24,32):
        for a in range(3,len(full)-length+1,8):
            b=a+length
            chars=text[2541053+a:2541053+b]
            row=full[a:b]
            log=HERE/f'fr_injective_{a}_{b}.log'
            r=solve(IDs(chars),row,41,8,16,log)
            r['log']=log.name
            result=dict(start=a,stop=b,injective=r)
            report['tested'].append(result)
            if r['status']!='INFEASIBLE':
                print(a,b,r['status'],flush=True)
                save()
                continue
            result['space']=exact(chars,row,((),[(' ',())]),8,HERE/f'fr_space_{a}_{b}.log')
            print(a,b,r['status'],result['space']['status'],flush=True)
            save()
            if result['space']['status']!='INFEASIBLE':
                continue
            codes=list(dict.fromkeys(prior[a:b]))
            assert len(codes)>=2
            control=''.join(chr(65+(codes[0] if u==codes[1] else u)) for u in prior[a:b])
            result['control']=exact(control,row,((),[(chr(65+codes[0]),())]),8,HERE/f'fr_control_{a}_{b}.log')
            if 'recipe' in result['control']:
                report['contradiction']=[a,b]
                save()
                print('EXCLUSION',a,b,flush=True)
                return
            save()


if __name__=='__main__':
    main()
