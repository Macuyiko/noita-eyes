import joint_key_free_reserve as m
pattern="1100000"
with m.Solver(name="glucose42",bootstrap_with=m.cnf) as s:
    s.set_phases([z if m.initial[i]==x else -z for (x,i),z in m.root.items()])
    v=s.solve(assumptions=[h if b=="1" else -h for h,b in zip(m.different[21:28],pattern)])
    print(v,flush=True)
    data=m.used[m.witness(s)] if v else None
    (m.here/"joint_pattern_last.json").write_text(m.json.dumps(dict(pattern=pattern,outcome=v,witness=data)))
