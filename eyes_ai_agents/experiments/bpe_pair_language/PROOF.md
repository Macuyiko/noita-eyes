# Canonical output language for the specified ordered-pass BPE

Scope: a finite base alphabet; rules replace all left-to-right nonoverlapping
occurrences of an ordered pair by a fresh symbol. Rules are applied in their
fixed order once. Every chosen pair occurs in a reachable training sequence.
This is the local experiment's precise algorithm, not a theorem about all
tokenizer implementations, pretokenizers or postprocessors.

Claim: after any number of these rules, a sequence is canonical iff every
adjacent pair belongs to a certain directed graph. Every single token is
canonical. Empty strings are canonical. Here canonical means expanding its
tokens to base characters and encoding again returns exactly those tokens.

Base case: before any merges every string of base symbols is canonical, so the
pair graph is complete. Inductively let the previous canonical language have
pair graph G, and the next rule be uv->z. Since uv is observed, G(u,v) is true.
Thus the isolated sequence uv is also canonical; z is reachable alone after
the rule. Older singleton tokens remain reachable, since a two-token rule
cannot change their singleton encodings.

For a candidate new output sequence q, expand each z back to uv, obtaining q'.
It is canonical after the new rule exactly when q' is canonical previously and
the new replacement pass sends q' to q. Internal uv in an expanded z satisfies
G by the premise. Other old-language restrictions occur at boundaries. Pulling
them back yields G'(p,z)=G(p,u), G'(z,q)=G(v,q), G'(z,z)=G(v,u), and unchanged
old-old edges. These expressions use the OLD graph before adding new bans.

The image of a single fresh-symbol replacement has a local description:

* If u!=v, no adjacent uv may remain. Expanded z tokens contain their own
  nonoverlapping uv occurrence; no other uv occurs across their boundaries.
* If u==v, runs of u become z...z with at most one leftover u at their end.
  This is equivalent to forbidding both uu and uz. Conversely a sequence
  avoiding those pairs expands each such run to an even or odd u-run whose
  left-to-right replacement returns the candidate sequence.

Intersect these single-pass conditions with the pulled-back old graph. The
result is again a pair-local language, proving the induction. In particular,
one only banning the original parent pairs misses inherited boundary bans and
the special self-overlap ban uz.

An independent checker implements this differently: it projects final tokens
back to each intermediate alphabet and pulls that stage's local bans onto
the first/last projected symbols. Literal expansion/re-encoding is a separate
oracle. Full examples and tests are in result.json/check.json. The graph is a
constraint on a KNOWN tokenizer's outputs; it does not supply an unknown Eyes
grammar, token meanings or the raw-symbol substitution.
