# Complete every relaxed optimal inventory

The independent inventory audit retained 217 raw-0 and
33 raw-1 inventories at the respective allocation lower
bounds. Freeze those lists. A physical deck at either
lower bound must use one of the listed inventories. If its
physical width were represented by a strictly cheaper
type with the same or broader eligibility, it would give
a relaxed solution below the already-proved minimum.

Enumerate all canonical compatible head masks for every
used type and cache them. Test each fixed inventory with
the incremental rank matching used by the previous join.
Use 35 seconds or 40 million masks per type, and per
inventory 5 million joined nodes or 30 seconds, with an
overall 145-second search budget per framing. A capped or
unrun inventory keeps its framing open at that budget.
Replay any physical witness in full. Calibrate the cached
driver on the earlier physical shuffled control.
