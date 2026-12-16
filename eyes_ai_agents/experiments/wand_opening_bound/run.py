import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def offsets(values,alphabet):
    candidates={values[0]-x for x in alphabet}
    for value in values[1:]:candidates&={value-x for x in alphabet}
    return sorted(candidates)
def main():
    receipt=json.loads((P/'source.json').read_text());assert receipt['sha256']==sha(P/'alphabets.lua')
    helper=(P/'alphabets.lua').read_text(encoding='utf-8')
    for s in ['digits = new{first="0", last="9"}','english = new{first="a", last="z"}',
              'alphabets.english123 = alphabets.english .. alphabets.digits','alphabet:find(c, nil, true) - 1']:assert s in helper
    alphabet='abcdefghijklmnopqrstuvwxyz0123456789';values=list(range(len(alphabet)))
    source=ROOT/'experiments/community_wand_source/source/wandstreaming'
    data=(source/'data.lua').read_text(encoding='utf-8');wand=(source/'init.lua').read_text(encoding='utf-8')
    for s in ['wand:reset()','local budget = 82','budget = budget + 3','wand:cast(budget, 3, value)']:assert s in data
    for s in ['self.value = self.value + value','self.current_cast:deal(value or 0)','self.current_cast:take(take or 1)']:assert s in wand
    # Supplied common-offset plants include alphabet extremes.
    for K in [0,17,83]:assert K in offsets([K+x for x in [0,35,4,19,2,11,6,29,7]],values)
    assert offsets([0,36],values)==[]
    cp=ROOT/'data/corpus.json';assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    c=json.loads(cp.read_text())['full'];assert sum(map(len,c.values()))==1036
    first={name:a[0] for name,a in c.items()};heads=list(first.values());possible=offsets(heads,values)
    assert offsets([v+7 for v in heads],values)==[K+7 for K in possible]
    low=max(heads)-max(values);high=min(heads)-min(values)
    result=dict(input_sha256=sha(cp),code_sha256=sha(Path(__file__)),plan_sha256=sha(P/'PLAN.md'),
                source_receipt_sha256=sha(P/'source.json'),source_hashes={name:sha(source/name) for name in ['data.lua','init.lua']},
                alphabet=alphabet,value_range=[0,35],first_outputs=first,possible_offsets=possible,
                required_offset_interval=[low,high],observed_span=max(heads)-min(heads),allowed_span=35,
                outcome='EXCLUDED_LITERAL_COMMON_FIRST_CAST' if not possible else 'UNKNOWN',
                synthetic_offsets=[0,17,83],negative=[0,36],translation_control=7)
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
