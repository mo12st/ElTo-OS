# Rust migration, stage 1

The dependency-free `elto-core` library parses Linux CPU, memory and process counters. `elto-native status|processes [--json]` is an experimental read-only executable. It does not replace the Python CLI or Monitor UI yet. No signals, root helpers, updates, snapshots or disk writes.

Build and test, as an unprivileged user:

    cd elto-core
    cargo test --locked --offline
    cargo build --release --locked --offline
    target/release/elto-native status --json

Local verification: Rust1.100.0,13 unit/live-read tests passed, release executable built and both JSON commands parsed successfully. This is authoring-host evidence only, not Arch/ElTo VM verification or a benchmark. No target binary is checked in. Current ISO build does not require Rust and stays unchanged while the native component is staged. Next gate: Arch toolchain build, JSON parity/error fixtures, then packaged experimental binary in a new ISO and VM test. Keep the Python implementation until feature parity passes.

## UI direction

Prefer Qt6/QML + KDE Kirigami, Rust backend via cxx-qt, after a small integration experiment. Keep PyQt6 scaffolds during the transition. Cxx-qt integrates Rust QObjects with Qt and requires Rust, C++ compiler, Qt/qmake, plus CMake for the CMake route. Slint is a possible alternative; its Qt backend currently uses software rendering and is opt-in. Do not claim Rust alone makes the system faster. Review licenses and dependencies, measure cold/warm build cost and same-VM startup/CPU/RSS before replacing working paths.

Pulse should reuse Plasma notification infrastructure, not add a redundant always-running service. Native privileged helpers, if needed later, require narrow scope and separate safety tests. The Monitor library currently supplies no End Task action.

Sources checked2026-11-24:
- https://kdab.github.io/cxx-qt/book/getting-started/index.html
- https://kdab.github.io/cxx-qt/book/concepts/build_systems.html
- https://develop.kde.org/frameworks/kirigami/
- https://docs.slint.dev/latest/docs/slint/guide/backends-and-renderers/backend_qt/
- https://github.com/slint-ui/slint/
