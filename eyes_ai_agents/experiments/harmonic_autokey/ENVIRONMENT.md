# N66 pre-fit dependency check

The initial command
`uv run --no-project python -B -c "import numpy,scipy; print('NumPy',numpy.__version__,'SciPy',scipy.__version__)"`
exited1 with `ModuleNotFoundError: No module named 'numpy'`.
No preflight, data fit, eigensystem or assignment was executed.

Use explicit isolated uv dependencies matching versions already recorded in this
workspace: `--with numpy==2.5.4 --with scipy==1.18.1`. This is dependency resolution,
not a search/model/budget/gate change or a repair of a recovery failure.
