# Preserved preflight import collision

First `preflight.py` exits1before its first native solve. N85's module named
model imported N81engine, whose plain `import model` resolved back to the
partially initialized N85module instead of N79kernel. Its call then raised
`TypeError: build() missing 2 required positional arguments: 'alignments' and 'H'`.
No tiny/full fit or preflight result existed.

Repair: load the immutable N79file via importlib under a unique module name;
append the exact N81slot-equality loop locally. Require every unconditioned
full-case proto hash to match its original N80/N81hash before any fit. This
is an import-isolation fix, not a model/input/budget/gate change. N79/N81files
remain unchanged. The original failed command is not relabeled successful.
