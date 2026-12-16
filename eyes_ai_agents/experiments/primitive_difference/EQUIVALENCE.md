# Why discrete-log relabeling alone is not another cipher test

Fix any primitive root g modulo83. The function

```text
b_g: {1,...,82} -> {0,...,81},  b_g(d)=log_g(d)
```

is a bijection. If an arbitrary homophonic character map H is fitted after
it, the resulting decoder is F(d)=H(b_g(d)). Conversely, for every arbitrary
map F on nonzero differences, choosing H(e)=F(g^e mod83) reproduces it exactly.

Therefore an unrestricted difference-to-character model and an unrestricted
log-difference-to-character model have identical decipherment capacity. Trying
several primitive roots merely reparametrizes the same free map. Different
heuristic outputs or seeds are not independent confirmation of exponentiation.

N17 genuinely restricts that class by fixing H(e)=A[((e+k) mod82) modL], so that
only a root and rotation remain. Its successful synthetic calibration tests
this finite construction. A high-scoring but incoherent Noita output does not
establish that the actual cipher is an exponentiation cipher, nor justify
adding arbitrary alphabet mixing after inspecting its suffix.

The h0/h1 policies differ in treatment of the first symbol and must be reported
separately. For h1, a coherent body alone would still require independent
support for the transmitted-IV interpretation of those first symbols.
