# ElTo read-only CLI foundation

Commands: elto status --json, elto diagnostics --json, elto hardware --json.
Reports real OS/kernel/memory/live state, root mount, swap/zram, failed services, network/audio and selected package versions. Missing commands and errors remain explicit. No driver writes, update, installation, tuning, rollback or disk writes.

Nine isolated tests and a local status invocation are checked. This is not Arch live-VM proof. Diagnostic output can include hardware identifiers and local paths; inspect before sharing. It is never uploaded automatically.
