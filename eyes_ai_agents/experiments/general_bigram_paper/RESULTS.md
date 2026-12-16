# N372 — published general-bigram method reviewed

No cipher result. Primary paper: Dunin, Van Eycke, Schmeh and Helm,
*Solving a 750-Letter General Bigram Substitution Challenge*, HistoCrypt2025,
pp133–140. https://dspace.ut.ee/items/806903ff-2f33-4676-a1be-5664bdb660b3

The method expands each cipher bigram to two separate substitution types,
changes one type's letter at a time, and penalizes duplicate plaintext pairs.
It uses a large trained8gram model with compressed4+4 lookup and about14GB
working memory. Larger64GB data did not improve the reported convergence.
Human cribs repaired partially recovered outputs; some proper names remained
uncertain. Convincing false solutions could score nearly as well as the answer.
Complete transition schedules and penalty formula are not supplied here.

The type expansion matches N368's reduction, so it does not by itself resolve
our failed endpoint-grouping recovery. The trained resource and soft pair
penalty differ from our local experiments. Published success is not a local
recovery gate or proof that the Eyes use this family. Resource acquisition is
separately scoped in N374; no additional target fit is performed in this review.

Direct PDF download timed out (fetch_receipt.json); no authenticated PDF bytes
are claimed. A cached web-rendered primary PDF was read and retained in
cached_pdf_view.txt and method_details.txt. These snapshots are tool-rendered
text, not original PDF files. The literal developer forum source was followed;
only its first page was reviewed. No external solver executed. All source
files and snapshots are bound by source_hashes.json. Sole corpus unchanged,
all1036 symbols retained; raw zero-based, header-inclusive, half-open coordinates.
