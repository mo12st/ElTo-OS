# ElTo kernel policy

- Default: `linux` (standard Arch kernel), shipped in the ISO.
- Planned fallback on installed systems: `linux-lts`. The current installer
  is an untested skeleton and does not implement an LTS install step. LTS is
  NOT included in the live ISO package list and has no boot-test evidence.
- Future: an optional experimental ElTo kernel (spec section 2, Phase 6).
  Only after the base distro is stable. No forked patches are planned
  beyond configuration; spec rule: do not apply aggressive or unverified
  kernel optimizations (section 10).
- Performance tuning: opt-in only. configs/90-elto-zram.conf and
  configs/zram-generator.conf are shipped as OPTIONAL templates under
  /usr/share/elto/tuning/ and are never applied automatically. No speed
  gain is claimed for them; measure on your hardware first.

No custom kernel is built. Live-image initramfs compatibility fixes are not new kernel capabilities. The optional GRUB basic-graphics entry adds nomodeset and is not separately VM-tested. No measured performance gain is claimed.
