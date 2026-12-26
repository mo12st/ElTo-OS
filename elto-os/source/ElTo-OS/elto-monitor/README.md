# ElTo Monitor foundation

Read-only Linux CPU/RAM, root filesystem usage, readable thermal zones and process list. Uses procfs and sysfs, no new dependency beyond existing PyQt6. Sampling every two seconds can be paused. CPU uses deltas; per-process CPU treats one logical CPU as 100%. PID/start-time pairs prevent reusing a previous sample for a different process. Missing/hidden/exited entries are reported, never invented. Root usage in a live image can be an overlay, not physical disk capacity. RSS includes shared pages.

No process termination, privilege escalation, custom theme layouts, localization or notification functions yet. Tests and offscreen Qt capture on the authoring host do not prove operation in the ElTo VM. Nine-theme layouts and accessibility/RTL/HiDPI gates remain pending.
