# Import failure before preflight/fits

Initial launcher exited1: importing N347's run.py to reuse block_layout also
requested its bare `gibbs` import, whose directory was not on sys.path. The
initial producer is preserved as run_initial.py. Copy the small block_layout
helper locally; continue importing conditional from the exact packaged N347
gibbs module in the new kernel. No preflight, plant generation, target fitting
or evaluated result occurred before this correction. Cipher, score, budget,
seeds and frozen PLAN are unchanged. Old producer files remain untouched.
