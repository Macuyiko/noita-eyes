"""Independent equal-position-pair audit; no experiment-runner imports."""
import hashlib
import itertools
import json
import math
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
NAMES = ('E1','W1','E2','W2','E3','W3','E4','W4','E5')


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def copy_runs(corpus):
    result = []
    for a, b in itertools.combinations(NAMES, 2):
        # Walk diagonals, tracking complete equal runs (not runner's starts).
        for offset in range(1 - len(corpus[a]), len(corpus[b])):
            i, j = max(0, -offset), max(0, offset)
            start, length = None, 0
            while i < len(corpus[a]) and j < len(corpus[b]):
                if corpus[a][i] == corpus[b][j]:
                    if not length:
                        start = i, j
                    length += 1
                else:
                    if length >= 4:
                        result.append([a,start[0],b,start[1],length])
                    length = 0
                i, j = i + 1, j + 1
            if length >= 4:
                result.append([a,start[0],b,start[1],length])
    return sorted(result)


def make_mask(corpus, runs):
    regions = json.loads((HERE / 'contexts.json').read_text())['regions']
    expected = [['E1',40,51],['E1',68,79],['W1',34,60],['W1',64,90],
                ['E2',39,71],['E2',74,106],['W2',18,32],['E3',24,38],['W3',23,37],
                ['E4',37,69],['W4',39,71],['E5',38,70],['E4',68,102],['W4',71,105],['E5',69,99]]
    assert regions == expected
    relations = json.loads((ROOT / 'data/relations.json').read_text())['windows']
    for a,i,b,j,length in relations + runs:
        regions.extend(([a,i,i+length],[b,j,j+length]))
    fixed = {name: set() for name in NAMES}
    for name, start, end in regions:
        assert 0 <= start < end <= len(corpus[name])
        fixed[name].update(range(start,end))
    source = (HERE / 'resources/analytical_overview.txt').read_text(encoding='utf-8-sig')
    for label, start in (('G1/B1',34),('G2/B2',64)):
        match = re.search(re.escape(label) + r':([^\r\n]+)',source)
        values = [int(value) for value in match.group(1).split()]
        assert len(values) == 26 and corpus['W1'][start:start+26] == values
        assert [i for i in range(len(corpus['W1'])-25) if corpus['W1'][i:i+26]==values] == [start]
    return fixed


def pair_counts(corpus, fixed):
    total, pinned, free = [0]*40, [0]*40, [0]*40
    strata = {'first_three':[0]*40,'remaining_six':[0]*40}
    for name in NAMES:
        locations = defaultdict(list)
        for position, value in enumerate(corpus[name]):
            locations[value].append(position)
        for positions in locations.values():
            for left, right in itertools.combinations(positions,2):
                distance = right-left
                if distance <= 40:
                    total[distance-1] += 1
                    if left in fixed[name] and right in fixed[name]:
                        pinned[distance-1] += 1
                    else:
                        free[distance-1] += 1
                        strata['first_three' if name in NAMES[:3] else 'remaining_six'][distance-1] += 1
    return {'total':total,'both_fixed':pinned,'free_endpoint':free,'free_strata':strata}


def conditional_draw(original, fixed, rng):
    result, attempts = {}, {}
    for name in NAMES:
        free = sorted(set(range(len(original[name]))) - fixed[name])
        values = [original[name][i] for i in free]
        for count in range(1,10001):
            draw = values.copy()
            rng.shuffle(draw)
            proposal = original[name].copy()
            for position,value in zip(free,draw):
                proposal[position] = value
            if all(proposal[i]!=proposal[i+1] for i in range(len(proposal)-1)):
                result[name], attempts[name] = proposal, count
                break
        else:
            raise AssertionError('conditional sampler exhausted; not a complete audited run')
    return result, attempts


def invariant_check(candidate, original, fixed):
    changed = total = 0
    for name in NAMES:
        assert len(candidate[name])==len(original[name])
        assert Counter(candidate[name])==Counter(original[name])
        assert all(candidate[name][i]!=candidate[name][i+1] for i in range(len(candidate[name])-1))
        for i in range(len(candidate[name])):
            if i in fixed[name]:
                assert candidate[name][i]==original[name][i]
            else:
                total += 1
                changed += candidate[name][i]!=original[name][i]
    return changed/total


def verify_tiny(stored, seed):
    cases = [([0,1,2,0,1,2],[0,5]),([0,1,0,2,1,2],[1,4]),
             ([2,0,1,0,2,1],[0,1]),([0,2,1,0,2,1],[2,3])]
    assert len(stored)==4
    for case,(row,fixed) in enumerate(cases):
        free = [i for i in range(6) if i not in fixed]
        valid = set()
        for permutation in itertools.permutations(row[i] for i in free):
            candidate = row.copy()
            for i,value in zip(free,permutation):
                candidate[i] = value
            if all(candidate[i]!=candidate[i+1] for i in range(5)):
                valid.add(tuple(candidate))
        rng, sampled = random.Random(seed+20000+case), set()
        for _ in range(1000):
            for attempt in range(10000):
                values = [row[i] for i in free]
                rng.shuffle(values)
                candidate = row.copy()
                for i,value in zip(free,values):
                    candidate[i] = value
                if all(candidate[i]!=candidate[i+1] for i in range(5)):
                    sampled.add(tuple(candidate))
                    break
            else:
                raise AssertionError('tiny sampler exhausted')
        assert sampled==valid
        assert stored[case]=={'case':case,'valid_permutations':len(valid),'sampled_support_exact':True}


def replay_positive(original, fixed, stored):
    rng = random.Random(stored['seed'])
    payload,_ = conditional_draw(original,fixed,rng)
    baseline = pair_counts(payload,fixed)['free_endpoint'][3]
    assert baseline==stored['baseline']
    pairs = [(name,i,j) for name in NAMES for i in range(len(original[name]))
             if i not in fixed[name] for j in range(i+1,len(original[name])) if j not in fixed[name]]
    current, accepts, attempts = baseline, 0, 0
    for attempt in range(1,200001):
        if current==baseline+12:
            break
        attempts=attempt
        name,i,j=rng.choice(pairs)
        row=payload[name]
        # Whole-row lag4 comparison, not runner's local delta.
        before=sum(row[k]==row[k+4] for k in range(len(row)-4))
        row[i],row[j]=row[j],row[i]
        change=sum(row[k]==row[k+4] for k in range(len(row)-4))-before
        if all(row[k]!=row[k+1] for k in range(len(row)-1)) and change>0 and current+change<=baseline+12:
            current+=change
            accepts+=1
        else:
            row[i],row[j]=row[j],row[i]
    assert current==baseline+12==stored['count']
    assert attempts==stored['proposals'] and accepts==stored['accepted_swaps']
    assert payload==stored['corpus'] and digest(payload)==stored['sha256']
    invariant_check(payload,original,fixed)
    assert pair_counts(payload,fixed)['free_endpoint'][3]==current


def main():
    path=ROOT/'results/conditional_gap.json'
    report=json.loads(path.read_text())
    for relative,expected in report['hashes'].items():
        assert sha(ROOT/relative)==expected,relative
    receipt=report['source_receipt']
    assert receipt['status']=='CACHED' and sha(HERE/'resources/analytical_overview.txt')==receipt['sha256']
    raw=json.loads((ROOT/'data/corpus.json').read_text())
    assert raw['schema']=='eyes-full-ciphertext-v1'
    corpus=raw['full']
    assert [len(corpus[name]) for name in NAMES]==[99,103,118,102,137,124,119,120,114]
    assert set(value for row in corpus.values() for value in row)==set(range(83))
    runs=copy_runs(corpus)
    assert runs==report['literal_copy_runs']
    fixed=make_mask(corpus,runs)
    assert {name:sorted(indices) for name,indices in fixed.items()}==report['mask_fixed_indices']
    assert digest({name:[i in fixed[name] for i in range(len(corpus[name]))] for name in NAMES})==report['mask_sha256']
    assert report['seed']==2026102714 and report['conditional_draws']==2048 and report['max_lag']==40
    verify_tiny(report['tiny_oracle'],report['seed'])
    rng=random.Random(report['seed'])
    assert len(report['controls'])==2048
    all_counts=[]
    for index,stored in enumerate(report['controls']):
        control,attempts=conditional_draw(corpus,fixed,rng)
        assert stored['index']==index and stored['sha256']==digest(control)
        assert attempts==stored['sampling_attempts']
        assert invariant_check(control,corpus,fixed)==stored['free_cell_changed_fraction']
        counts=pair_counts(control,fixed)
        assert counts==stored['counts']
        all_counts.append(counts)
    target=pair_counts(corpus,fixed)
    assert target==report['target_counts']
    assert all(counts['both_fixed']==target['both_fixed'] for counts in all_counts)
    for lag,stored in enumerate(report['all_lag_summaries']):
        values=[counts['free_endpoint'][lag] for counts in all_counts]
        actual=target['free_endpoint'][lag]
        mean=sum(values)/2048
        expected={'lag':lag+1,'target_total':target['total'][lag],
                  'target_both_fixed':target['both_fixed'][lag],'target_free_endpoint':actual,
                  'null_free_mean':mean,'null_free_sd':math.sqrt(sum((x-mean)**2 for x in values)/2048),
                  'null_free_min':min(values),'null_free_max':max(values),
                  'null_strictly_below':sum(x<actual for x in values),'null_equal':values.count(actual),
                  'null_strictly_above':sum(x>actual for x in values)}
        assert stored==expected
    reference=[counts['free_endpoint'][3] for counts in all_counts]
    assert len(report['positive_controls'])==4
    for index,stored in enumerate(report['positive_controls']):
        assert stored['seed']==report['seed']+10000+index and stored['status']=='PLANTED'
        replay_positive(corpus,fixed,stored)
        fraction=sum(x<stored['count'] for x in reference)/2048
        assert fraction==stored['fraction_null_strictly_below']
        assert stored['detected']==(fraction>=.99)
    capable=all(item['detected'] for item in report['positive_controls'])
    assert capable==report['capability_passed']
    lead=capable and sum(x<target['free_endpoint'][3] for x in reference)/2048>=.99
    assert lead==report['primary_lag4_residual_lead']
    expected='RESIDUAL_LAG4_LEAD' if lead else 'NO_RESIDUAL_LAG4_LEAD' if capable else 'UNKNOWN_CAPABILITY_GATE_FAILED'
    assert expected==report['status']
    audit={'schema':'eyes-conditional-gap-independent-pair-audit-v1',
           'report_sha256':sha(path),'checker_sha256':sha(Path(__file__)),
           'conditional_controls_independently_counted':2048,'lags_per_control':40,
           'positive_constructions_replayed':4,'fixed_cells':sum(map(len,fixed.values())),
           'lag4_total':target['total'][3],'lag4_both_fixed':target['both_fixed'][3],
           'lag4_free_endpoint':target['free_endpoint'][3], 'result':expected,
           'scope':'Retrospective conditional clue audit; no discovery p-value, cipher exclusion or solution.'}
    output=ROOT/'results/conditional_gap_audit.json'
    output.write_text(json.dumps(audit,indent=2)+'\n',encoding='utf-8')
    print('PASS:2048conditional controls ×40lags independently counted by equal-position pairs')
    print('PASS:all histograms/fixed contexts/no-doubles, four positive constructions and tiny sampler support')
    print('Lag4:',target['total'][3], 'total;',target['both_fixed'][3],'fixed;',target['free_endpoint'][3],'free')
    print('Result:',expected,'Audit SHA256:',sha(output))


if __name__=='__main__':
    main()
