# ElTo kernel policy

- Default: `linux` (standard Arch kernel), shipped in the ISO.
- Fallback on installed systems: `linux-lts`, installed by the installer
  post-install step (spec section 2). It is NOT in the live ISO because
  an archiso live environment boots exactly one kernel.
- Future: an optional experimental ElTo kernel (spec section 2, Phase 6).
  Only after the base distro is stable. No forked patches are planned
  beyond configuration; spec rule: do not apply aggressive or unverified
  kernel optimizations (section 10).
- Performance tuning: opt-in only. configs/90-elto-zram.conf and
  configs/zram-generator.conf are shipped as OPTIONAL templates under
  /usr/share/elto/tuning/ and are never applied automatically. No speed
  gain is claimed for them; measure on your hardware first.
