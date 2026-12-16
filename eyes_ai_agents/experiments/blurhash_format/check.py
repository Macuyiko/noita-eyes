"""Standard BlurHash length/header gate, no foreign source execution."""
import hashlib
import json
from pathlib import Path

P=Path(__file__).resolve().parent
R=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ALPHABET='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz#$%*+,-.:;=?@[]^_{|}~'
assert len(ALPHABET)==len(set(ALPHABET))==83

def required(first):
    if not 0<=first<=80:
        return None
    nx=first%9+1
    ny=first//9+1
    return 4+2*nx*ny

def valid_length(digits):
    return bool(digits) and len(digits)==required(digits[0])

allowed={}
for nx in range(1,10):
    for ny in range(1,10):
        size=(nx-1)+9*(ny-1)
        # 3429=9*19^2+9*19+9: zero AC, represented in two base83 digits.
        digits=[size,0,0,0,0,0]+[41,26]*(nx*ny-1)
        assert valid_length(digits)
        assert not valid_length(digits[:-1]) and not valid_length(digits+[0])
        # Independent literal-field enumeration of allowed lengths.
        length=len([None]*6+[None,None]*(nx*ny-1))
        allowed.setdefault(length,[]).append([nx,ny])
example='LlMF%n00%#MwS|WCWEM{R*bbWBbH'
assert valid_length([ALPHABET.index(x) for x in example])
corpus=json.loads((R/'data/corpus.json').read_text())
assert sum(map(len,corpus['full'].values()))==1036
results=[]
for name in corpus['names']:
    a=corpus['full'][name]
    for h in (0,1):
        count=len(a)-h
        natural=required(a[h])
        control=[(17*x+9)%83 for x in a]
        assert (len(control)-h in allowed)==(count in allowed)
        results.append(dict(panel=name,h=h,length=count,first_digit=a[h],
            natural_header_required_length=natural,
            natural_header_matches=(count==natural),
            possible_sizes_any_digit_relabeling=allowed.get(count,[])))
source_meta=json.loads((P/'source/commit.json').read_text())
assert source_meta['sha']=='712a47f946b98c30097eb1ada086ea00b18681ec'
sources=[]
for name in ['Algorithm.md','Readme.md','encode.ts','decode.ts']:
    path=P/'source'/name
    remote=name if name.endswith('.md') else 'TypeScript/src/'+name
    sources.append(dict(local='source/'+name,sha256=sha(path),
        url='https://raw.githubusercontent.com/woltapp/blurhash/'+source_meta['sha']+'/'+remote))
out=dict(corpus_sha256=sha(R/'data/corpus.json'),code_sha256=sha(Path(__file__)),
    plan_sha256=sha(P/'PLAN.md'),sources=sources,coordinates='zero-based, header-inclusive; h removes full[0:1] explicitly',
    keys='none',preexposed=True,allowed_lengths=sorted(allowed),results=results,
    impossible_both_framings=[name for name in corpus['names'] if
        all(not x['possible_sizes_any_digit_relabeling'] for x in results if x['panel']==name)],
    recovery_sizes=81,one_digit_damages=162,upstream_example=True,
    relabel_control_length_invariant=True)
(P/'result.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(dict(results=results,impossible_both=out['impossible_both_framings']),indent=2))
