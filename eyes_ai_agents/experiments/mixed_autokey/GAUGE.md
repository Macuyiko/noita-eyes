# Gauge and raw-label renaming scope

This is an audit clarification, not a change to N23's frozen cipher, reset,
gauge, search, score or admission protocol. The original protocol shorthand
“GLOBAL renaming alone is an invariance” requires the following reset condition.

With fixed previous raw label0 at every panel start, a global raw-label
permutation r fixing0 is an exact invariance. Set

```text
a = inverse_mod83(q(r_inverse(1)))
q_r(x) = a*q(r_inverse(x)) mod83
F_r(d) = F(inverse_mod83(a)*d mod83)
```

Then q_r(0)=0,q_r(1)=1 and all decoded characters, including first symbols,
are unchanged on the renamed corpus. A general r not fixing0 also preserves
the body decoding under the corresponding key transform, but can change the
first decoded symbol per panel because the hypothetical reset remains raw0,
not r(0). Do not claim full exact invariance for that case.

No global raw-renaming null is fitted in N23. Stage1 is synthetic-only; its
independently audited admission must precede any target fitting. The planned
Stage2 N18 conditional panelwise controls are not globally equivalent and are
unchanged. Thus this correction removes an overbroad invariance statement,
not a failed gate, changed control budget or chosen replacement model.
