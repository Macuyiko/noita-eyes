import hashlib,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(P))
from prepare import sha,digest
from runtime import launch
def main():
    pre=json.loads((P/'preflight.json').read_text());assert pre['status']=='PASS' and pre['worker_sha256']==sha(P/'worker.py') and pre['runtime_sha256']==sha(P/'runtime.py')
    resource=json.loads((P/'resource.json').read_text());truth=json.loads((P/'truth.json').read_text());rows=json.loads((ROOT/'data/corpus.json').read_text())['full'];ci=json.loads((ROOT/'experiments/omission_actual/inputs.json').read_text());control=dict(zip(rows,next(c['full'] for c in ci['cases'] if c['name']=='control')));assert sum(map(len,rows.values()))==1036
    dependencies=[ROOT/'data/corpus.json',ROOT/'experiments/omission_actual/inputs.json',ROOT/'experiments/homophonic_language/resources/en.txt']+[P/f for f in ['PLAN.md','prepare.py','resource.json','worker.py','runtime.py','preflight.py','preflight.json','truth.json','run.py']]
    r={'hashes':{str(p.relative_to(ROOT)):sha(p) for p in dependencies},'profiles':[]}
    def save():(P/'result.json').write_text(json.dumps(r,indent=2)+'\n')
    for label,data in [('plant',truth['raw']),('actual',rows),('control',control)]:
        job={'n':83,'size':37,'prefixes':[row[:2*len(row)//3] for row in data.values()],'automaton':resource['automaton'],'seconds':90};inp=P/f'{label}.job.json';out=P/f'{label}.freeze.json';assert not inp.exists();inp.write_text(json.dumps(job)+'\n');process=launch([sys.executable,'-X','utf8','-B',str(P/'worker.py'),str(inp),str(out)],label,P)
        result=json.loads(out.read_text()) if process['exit_code']==0 and out.exists() else {'status':'UNKNOWN_'+str(process['watchdog']) if process['watchdog'] else 'WORKER_ERROR','q':None,'increments':None}
        entry={'label':label,'input_sha256':digest(data),'job_sha256':sha(inp),'ordered_prefix_sha256':digest(job['prefixes']),'process':process,'result':result,'stdout_sha256':sha(P/f'{label}.stdout'),'stderr_sha256':sha(P/f'{label}.stderr')};r['profiles'].append(entry);save()
        if result['q'] is not None:
            q=result['q'];inc=result['increments'];reverse={v:i for i,v in enumerate(inc)};decoded={name:[reverse.get((q[b]-q[a])%83) for a,b in zip(row,row[1:])] for name,row in data.items()};entry['decoded']=decoded;entry['texts']={name:''.join('?' if v is None else resource['alphabet'][v] for v in vals) for name,vals in decoded.items()};entry['reserve_unknown']=sum(v is None for name,row in data.items() for v in decoded[name][2*len(row)//3-1:])
            if label=='plant':
                entry['reserve_correct']=sum(resource['alphabet'][v]==truth['plaintext'][name][i] if v is not None else False for name,row in data.items() for i,v in enumerate(decoded[name]) if i>=2*len(row)//3-1);scale=pow((truth['q'][1]-truth['q'][0])%83,-1,83);entry['canonical_q_matches']=sum(x==((v-truth['q'][0])*scale)%83 for x,v in zip(q,truth['q']))
            save()
        print(label,result['status'],process['seconds'],process['sampled_private_peak'],entry.get('reserve_correct'),flush=True)
    r['terminal']=True;save()
if __name__=='__main__':main()
