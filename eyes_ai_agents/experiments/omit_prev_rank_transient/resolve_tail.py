import json
import subprocess
import tempfile
from pathlib import Path

from run import CORPUS_JSON, HERE, IMAGE, WINDOWS, decode, differing_slots, format_corpus, parse_results, sha


def main():
    corpus=CORPUS_JSON.read_bytes()
    evidence=(HERE/'result.json').read_bytes()
    prior=json.loads(evidence)
    assert prior['corpus_sha256']==sha(corpus)
    source=(HERE/'c1rank.cpp').read_bytes()
    assert prior['code_sha256']==sha(source)
    capped=[r for r in prior['eyes']['records'] if r['native']['status']==2]
    assert len(capped)==1
    rule=capped[0]['rule']
    assert rule['label']=='REV_TAIL|s1|K37'
    full=json.loads(corpus)['full']
    rows=[full[name][1:] for name in ('W1','E2')]
    assert sum(map(len,full.values()))==1036
    corpus_input=format_corpus(*rows).encode()
    native_rule=(f"0 {rule['K']} {rule['stride']} "+' '.join(map(str,rule['trigger']))+'\n').encode()
    with tempfile.TemporaryDirectory(prefix='eyes-tail-') as folder:
        place=Path(folder)
        (place/'c1rank.cpp').write_bytes(source)
        (place/'corpus').write_bytes(corpus_input)
        (place/'rule').write_bytes(native_rule)

        def docker(command,timeout):
            return subprocess.run(['docker','run','--rm','--cpus=12','--mount',
                                   f'type=bind,source={place},target=/w','-w','/w',
                                   '--entrypoint',command[0],IMAGE,*map(str,command[1:])],
                                  capture_output=True,text=True,timeout=timeout,check=True).stdout.strip()

        docker(['g++','-std=c++17','-O3','-fopenmp','-Wall','c1rank.cpp','-o','c1rank'],50)
        summary=docker(['/w/c1rank','corpus','rule','output',1,1,250_000_000,140,1,1,1],180)
        output=(place/'output').read_bytes()
    (HERE/'tail_skip1.txt').write_bytes(output)
    decoded=parse_results(output.decode())
    assert len(decoded)==1
    rec=dict(rule=rule,skip=1,native=decoded[0])
    if decoded[0]['status']==1:
        key=decoded[0]['init_deck']
        words,slots=map(list,zip(*(decode(key,row,rule['stride'],rule['trigger']) for row in rows)))
        assert all(len(words[a])>=lo+n and len(words[b])>=hi+n and
                   words[a][lo:lo+n]==words[b][hi:hi+n] for a,lo,b,hi,n in WINDOWS)
        diffs=differing_slots(slots)
        assert all(q in ([],[0]) for q in diffs)
        rec.update(root_sha256=sha(bytes(key)),body_lengths=list(map(len,words)),slot_differences=diffs)
    result=dict(corpus_sha256=sha(corpus),history_sha256=sha(evidence),
                code_sha256=sha(source),runner_sha256=sha(Path(__file__).read_bytes()),
                seconds_cap=140,node_cap=250_000_000,records=[rec],summary=summary,
                corpus_input_sha256=sha(corpus_input),rules_sha256=sha(native_rule),output_sha256=sha(output))
    (HERE/'tail.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(summary,decoded[0]['seconds'],decoded[0]['nodes'],flush=True)


if __name__=='__main__':
    main()
