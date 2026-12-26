# Low-spec track, proposed acceptance targets

Status: test plan, not minimum system requirements. No low-spec or older physical hardware claim yet.

## Matrix

- Baseline:4GiB RAM,2 vCPU,1280x720, basic virtual graphics.
- Stretch:2GiB RAM,1 vCPU, same display. No guarantee before tests pass.
- Record KVM/TCG, host CPU, guest kernel, storage/cache state and renderer. VM CPU count does not simulate every old CPU/GPU. Physical coverage needs real devices.
- Measure installed disposable-disk image separately from live ISO. Live squashfs/overlay/loading changes memory and boot behavior. No host disks or personal files.

## Initial budgets, goals only

On the defined installed KVM reference: idle used memory <=1.2GiB at5 minutes, averaged idle guest CPU <=3%, cold boot-to-interactive <=60 seconds, launcher/file-manager response <=2 seconds baseline and <=4 seconds stretch. Record three cold boots and p50/p95 interaction response over at least20 actions. Boot clock runs from QEMU start through an actually responding launcher, not just a desktop image.

Memory is MemTotal-MemAvailable, with cache/shared memory caveats. CPU uses aggregate procfs deltas at2-second intervals over10 minutes, report average and peak. Record process RSS separately without summing it as unique memory. OOMs, UI freezes, failed app launches or unreadable UI fail regardless of the numerical budget. Adjust targets openly if measured evidence requires it.

## Low-effects variants

All nine identities need readable opaque surfaces instead of expensive blur, no animated wallpaper, short/off animations, no redundant polling daemons, and a clear reset. Preserve navigation, focus, notifications, Arabic/RTL and contrast. Appearance follows identity without claiming live glass effects on weak graphics. No automatic changes to the user's existing effects until an explicit mode is selected.

## Workload and pressure

Cold boot;10-minute idle; launcher, Dolphin, terminal; window dragging; Arabic/mixed input; multi-app pressure. Compare zram off/on with a standard zstd configuration, record compression CPU cost, swap pressure, OOMs and recovery responsiveness. Zram remains inactive/opt-in until measured. Never touch disk swap or personal files as a test shortcut. No silent disabling of normal features to pass budgets.
