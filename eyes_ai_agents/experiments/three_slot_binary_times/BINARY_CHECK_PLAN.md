# Check the original raw proof without Windows text-mode truncation

The Windows checker exited at about 1.74 MB of a 260 MB binary
proof. The first embedded byte 0x1A occurs at offset 1,738,737.
Retain the original failure and original proof. Recheck exactly the
same proof and formula with the Linux N859 checker in read-only
container mounts, 180s native and 210s outside. Require an explicit
VERIFIED marker and exit zero. No new SAT search.
