# Preserved pre-search failures

1. Initial command `uv run --no-project --with numpy==2.5.4 --with
   numba==0.68.1 python -B experiments/posterior_deck/test_engine.py` exited1.
   Tiny law enumeration and model/initial mechanics checks had run, but Numba's
   compilation of the posterior's matrix multiplication raised:
   `ImportError: scipy 0.16+ is required for linear algebra`, caused by
   `ModuleNotFoundError: No module named 'scipy'`.
   No preflight artifact/full fit/evaluation existed. Resolution: include pinned
   SciPy1.18.1in the environment; no algorithm/protocol/gate change.
