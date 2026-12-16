import itertools,json
from encode import HERE,ROOT,build,write,values,verify_clauses
from oracle import literal_decode,physical_model
import check
def main():
    assert not(HERE/'preflight.json').exists()
    prior=json.loads((ROOT/'experiments/naugam_partner_unique/preflight.json').read_bytes());cases=[]
    for rec in prior['cases']:
        assign=[]
        if rec['valid_keys']:
            decoded=literal_decode(rec['rows'],rec['valid_keys'][0],rec['parameter'])
            assign=[[i,t,word[t]]for i,word in enumerate(decoded)for t in range(1,min(3,len(word))) ]
        cases.append(dict(tag=rec['tag'],rows=rec['rows'],parameter=rec['parameter'],assignments=assign))
    bad=cases[-1];cases.append(dict(tag='tiny7',rows=bad['rows'],parameter=bad['parameter'],assignments=[[0,1,0],[0,1,1]]))
    for rec in cases:
        c,z=build(rec['rows'],rec['parameter'],rec['assignments']);write(rec['tag'],c,z)
        keys=[]
        for key in itertools.permutations(range(rec['parameter'][0])):
            word=check.stationary(rec['rows'],key,rec['parameter'])
            if word is not None and all(word[i][t]==h for i,t,h in rec['assignments']):
                keys.append(list(key));truth=values(z,list(key),word);verify_clauses(c.clauses,truth);physical_model(z,truth)
        rec['valid_keys']=keys
    (HERE/'preflight.json').write_text(json.dumps(dict(status='PREPARED',cases=cases),indent=2)+'\n')
    report=check.small();report['cases']=cases
    (HERE/'preflight.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(dict(status='PASS',roots=report['roots'],valid_counts=[len(v['valid_keys'])for v in cases])))
if __name__=='__main__':main()
