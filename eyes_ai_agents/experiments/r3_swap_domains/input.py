from run import HERE, load_corpus
rows=[r[1:] for r in load_corpus().values()]
(HERE/'eyes.in').write_text('\n'.join(' '.join(map(str,[len(r),*r])) for r in rows))
