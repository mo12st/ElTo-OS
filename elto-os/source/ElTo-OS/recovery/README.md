# ElTo recovery

The design is documentation/DESIGN-snapshots.md. Summary:

- Manual recovery TODAY: boot any snapshot from the GRUB "ElTo snapshots"
  submenu (grub-btrfs, on installed systems), or the ISO's basic-graphics
  entry, or a TTY (Ctrl+Alt+F3) if the graphical desktop fails.
- Planned Phase 5: boot counting + elto-boot-success.service + a
  confirmation-based (never silent) fallback to the last known-good
  snapshot.
- Hard rules from the spec: never auto-rollback on a harmless failure,
  never delete the last known-good state, keep recovery reachable without
  the graphical desktop.

Nothing in this directory is executable yet, on purpose: recovery
automation that has never been tested is worse than none.
