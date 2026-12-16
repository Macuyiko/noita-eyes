from pathlib import Path
p=Path(__file__).resolve().parent
s=(p/'cert.py').read_text().replace('bootstrap_with=E.clauses)','bootstrap_with=E.clauses,with_proof=True)')
s=s.replace('            if status is False:break','            if status is False:\n                proof=solver.get_proof();break')
s=s.replace("    if status is False:\n        with", "    if status is False:\n        (HERE/(name+'.inc.drat')).write_text('\\n'.join(proof)+'\\n')\n        with")
s=s.replace("        jobs.append(tuple(d[key] for key in ('family','stride','width')))","        job=tuple(d[key] for key in ('family','stride','width'))\n        name='proof_'+'_'.join(map(str,job))\n        if not (HERE/(name+'.checked')).exists():jobs.append(job)")
(p/'cert_incremental.py').write_text(s)
