import gzip, hashlib, json, random, re, time, unicodedata
from pathlib import Path
import numpy as np

P = Path(__file__).resolve().parent
R = P.parents[1]
SOURCES = {
    'en': 'experiments/english_grimm_source/raw_2591.txt',
    'fi': 'experiments/lumikki_rank_source/raw_collection.txt',
    'de': 'experiments/german_homophony/de.txt',
}
sha = lambda b: hashlib.sha256(b).hexdigest()
dump = lambda o: json.dumps(o, sort_keys=True, separators=(',', ':')).encode()

def words(path):
    text = path.read_bytes().decode('utf-8-sig')
    a = re.search(r'^\*\*\* START OF .*\*\*\*\s*$', text, re.M)
    b = re.search(r'^\*\*\* END OF .*\*\*\*\s*$', text, re.M)
    assert a and b and a.end() < b.start()
    return re.findall(r'\w+', unicodedata.normalize('NFC', text[a.end():b.start()]).lower())

def scan(row, source, h):
    end = 2 * len(row) // 3
    seen, pairs = {}, []
    for i, c in enumerate(row[h:end]):
        if c in seen: pairs.append([seen[c], i])
        else: seen[c] = i
    count = max(0, len(source) - (len(row) - h) + 1)
    ids = {}; values = np.array([ids.setdefault(w, len(ids)) for w in source], dtype=np.int32)
    live = np.arange(count, dtype=np.int64)
    failed = np.zeros(count, dtype='<u2')
    for k, (a, b) in enumerate(pairs, 1):
        bad = values[live + a] != values[live + b]
        failed[live[bad]] = k
        live = live[~bad]
        if not len(live): break
    return dict(pairs=pairs, count=count, survivors=live.tolist(), fit_raw=[h, end]), failed

def join(rows, source, scans, h):
    if any(not v['survivors'] for v in scans.values()):
        return dict(status='NO_LOCAL_DOMAIN', empty=[n for n,v in scans.items() if not v['survivors']])
    order = sorted(rows, key=lambda n: (len(scans[n]['survivors']), n))
    nodes = 0; began = time.monotonic(); capped = False
    def dfs(k, mapping, starts):
        nonlocal nodes, capped
        if k == len(order): return mapping, starts
        n = order[k]; row = rows[n]; end = 2 * len(row) // 3
        for at in scans[n]['survivors']:
            if nodes >= 100000 or time.monotonic()-began > 60:
                capped = True; return None
            nodes += 1; new = dict(mapping)
            for c,w in zip(row[h:end], source[at:at+end-h]):
                if c in new and new[c] != w: break
                new[c] = w
            else:
                answer = dfs(k+1, new, dict(starts, **{n:at}))
                if answer is not None: return answer
                if capped: return None
        return None
    answer = dfs(0, {}, {})
    out = dict(status='UNKNOWN_BUDGET' if capped else 'NO_JOINT_MAP', nodes=nodes)
    if answer is not None:
        mapping, starts = answer
        frozen = dict(mapping={str(k):v for k,v in mapping.items()}, starts=starts)
        out = dict(status='FROZEN_PREFIX_WITNESS', nodes=nodes, frozen=frozen, frozen_sha256=sha(dump(frozen)))
        reserve = {}
        for n,row in rows.items():
            end=2*len(row)//3; expected=source[starts[n]+end-h:starts[n]+len(row)-h]
            predictions=[mapping.get(c) for c in row[end:]]
            reserve[n]=dict(predictions=predictions, expected=expected, correct=sum(a==b for a,b in zip(predictions,expected)), unknown=predictions.count(None))
        out['reserve']=reserve
    return out

def calibrate(rows,h,seed):
    rng=random.Random(seed); pool=[f'word{i}' for i in range(83)]; rng.shuffle(pool)
    source=[]; starts={}
    for n,row in rows.items():
        starts[n]=len(source); source += [pool[c] for c in row[h:]] + [f'separator{n}']
    scans={n:scan(row,source,h)[0] for n,row in rows.items()}
    for n in rows: assert starts[n] in scans[n]['survivors']
    fit={c:pool[c] for row in rows.values() for c in row[h:2*len(row)//3]}
    assert all(fit[c]==pool[c] for row in rows.values() for c in row[2*len(row)//3:])
    result=join(rows,source,scans,h)
    assert result['status']=='FROZEN_PREFIX_WITNESS'
    assert sum(v['correct'] for v in result['reserve'].values())==348
    return dict(h=h,seed=seed,key=pool,source=source,true_starts=starts,scans=scans,result=result)

def main():
    corpus=json.loads((R/'data/corpus.json').read_text()); rows=corpus['full']; assert sum(map(len,rows.values()))==1036
    control_input=json.loads((R/'experiments/omission_actual/inputs.json').read_text())
    control=dict(zip(corpus['names'],next(c['full'] for c in control_input['cases'] if c['name']=='control')))
    calibration=[calibrate(rows,0,352001),calibrate(rows,1,352002)]
    a,fail=scan([1,2,1,3,4,5],['a','b','c','d','e','f'],0)
    assert a['survivors']==[] and fail.tolist()==[1]
    for row in ([0,1,0,2,1,3],[1,1,2,2,3,3]):
        source=['a','b','a','c','b','d','a','a','b','b','c','c']
        s,_=scan(row,source,0)
        direct=[]
        for at in range(len(source)-len(row)+1):
            m={}; ok=True
            for c,w in zip(row[:4],source[at:at+4]):
                if c in m and m[c]!=w: ok=False
                m[c]=w
            if ok: direct.append(at)
        assert s['survivors']==direct
    result=dict(inputs={},calibration=calibration,cases=[])
    paths=['data/corpus.json','experiments/omission_actual/inputs.json',*SOURCES.values()]
    result['inputs']={p:sha((R/p).read_bytes()) for p in paths}
    for lang,path in SOURCES.items():
        source=words(R/path)
        for label,data in [('actual',rows),('control',control)]:
            for h in (0,1):
                scans={}
                for n,row in data.items():
                    record,failed=scan(row,source,h)
                    file=f'{lang}_{label}_h{h}_{n}.u16le.gz'
                    (P/file).write_bytes(gzip.compress(failed.tobytes(),mtime=0))
                    record.update(certificate=file,certificate_sha256=sha((P/file).read_bytes()))
                    scans[n]=record
                entry=dict(language=lang,input=label,h=h,word_count=len(source),word_sequence_sha256=sha(dump(source)),scans=scans,joint=join(data,source,scans,h))
                result['cases'].append(entry)
                print(lang,label,h,len(source),entry['joint']['status'],[len(v['survivors']) for v in scans.values()],flush=True)
    result['code_sha256']=sha(Path(__file__).read_bytes()); result['plan_sha256']=sha((P/'PLAN.md').read_bytes())
    (P/'result.json').write_bytes(json.dumps(result,indent=2).encode()+b'\n')

if __name__=='__main__': main()
