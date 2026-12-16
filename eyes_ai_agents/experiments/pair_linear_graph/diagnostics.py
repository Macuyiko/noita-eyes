"""Post-evaluation selection/setup summary; no fitting or model changes."""
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def claws(record):
    neighbors={i:set() for i in record['included']}
    for a,b in record['edges']:neighbors[a].add(b);neighbors[b].add(a)
    return sum(not any(b in neighbors[a] for a,b in itertools.combinations(leaves,2)) for center in neighbors for leaves in itertools.combinations(sorted(neighbors[center]),3))

def main():
    result=json.loads((HERE/'source_fit.json').read_bytes());audit=json.loads((HERE/'audit.json').read_bytes());assert audit['status']=='PASS'
    graphs=[r for r in result['trace'] if 'edges' in r]
    centers=Counter(c['center'] for r in graphs for c in r['cuts'] if c['kind']=='claw')
    out=dict(post_evaluation=True,selection_changed=False,candidate_graphs=len(graphs),solve_calls=len(result['trace']),
             claw_center_histogram=dict(sorted(centers.items())),claws_at_centers_0_or_1=centers[0]+centers[1],
             total_claws=sum(centers.values()),before_search_seconds=sum(r['search_start_seconds'] or 0 for r in result['trace']),
             native_seconds=sum(r['native_seconds'] for r in result['trace']),total_seconds=result['seconds'],
             search_started_calls=sum(r['search_start_seconds'] is not None for r in result['trace']),
             first_graph_total_claws=claws(graphs[0]),last_graph_total_claws=claws(graphs[-1]),
             last_call_status=result['trace'][-1]['status'],last_call_branches=result['trace'][-1]['branches'],
             last_call_search_start_seconds=result['trace'][-1]['search_start_seconds'],
             source_fit_sha256=sha(HERE/'source_fit.json'),audit_sha256=sha(HERE/'audit.json'),code_sha256=sha(HERE/'diagnostics.py'))
    (HERE/'diagnostics.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out),flush=True)

if __name__=='__main__':main()
