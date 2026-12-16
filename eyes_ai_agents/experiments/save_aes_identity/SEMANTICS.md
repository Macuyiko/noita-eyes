# Static identity derivation

N149 loads the first16bytes of string field0 as the initial key words at
VA0x42b106..0x42b179, expands through word43 by0x42b180..0x42b204. The previous
word is rotated/substituted every fourth word and the indexed round constant is
XORed into its first byte before four-word-back XOR. New full-table comparison
matches all256Sbox entries and Rcon[1:11]; index0=0x8d is unused by that loop.

In helper0x42b210, each iteration handles four adjacent bytes a0..a3 and the
loop runs four times. The load/XOR span0x42b220..0x42b244 forms
t=a0 XOR a1 XOR a2 XOR a3. The four output spans
[0x42b244:0x42b262),[0x42b262:0x42b279),[0x42b279:0x42b293),
[0x42b293:0x42b2a6) compute
out[i]=a[i] XOR t XOR xtime(a[i] XOR a[(i+1)mod4]).
Each xtime doubles a byte modulo256 and XORs0x1b when the input high bit is set,
implemented with shift7 and multiplication by0x1b. The first/last inputs saved
at stack bytes-2/-3 prevent overwritten outputs from changing later inputs.
Distributing linear xtime over XOR yields coefficient rows
[2,3,1,1],[1,2,3,1],[1,1,2,3],[3,1,1,2], exactly AES MixColumns.
The 1024single-component and32basis fixtures check the mathematical comparison;
algebraic linearity, not these fixtures alone, extends it to all four-byte inputs.

N149's0x42b2f9..0x42b48c applies initial key XOR, nine rounds of the matching
substitution/permutation/MixColumns/key XOR, and a final round without MixColumns.
Its permutation rotates state row1 by1,row2 by2,row3 by3 (column-major state).
The key length16 and ten rounds identify AES-128. Field1's first16bytes are copied
at0x809b7b..0x809b8d into context offset176;0x42b2f9 loads that block.
0x42b48c..0x42b4af increments it as a big-endian128bit counter, and
0x42b4b7..0x42b4c6 XORs generated block bytes with successive buffer bytes.
That is CTR's forward-block/counter/XOR construction. The wrapper starts a fresh
context on each invocation; no claim of secure counter management is made.

Reference comparison: [FIPS197](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.197-upd1.pdf),
sections5.1/5.2 specify these AES transformations; [SP800-38A](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-38a.pdf),
section6.5 specifies the counter/output-XOR construction. Cached primary tool
responses are rendered text, not independently downloaded/authenticated PDF bytes.
Two direct source opens and eight cached find operations; no additional URL/search.

This is a static implementation identification by explicit code/table/specification
comparison. It is not a formal machine-code equivalence proof, executed save-file
round trip, FIPS implementation certification, or proof of linkage to the Eyes.
