# ElTo Classic installer design handoff

Concept art only. These screens are not screenshots of Calamares, an installation or a reboot. Package sizes, completion, and progress must come from the real backend, never this artwork.

## Visual tokens

See tokens.json for exact colors. Background #e4efe7; sidebar #d3e6d9; content #f9fcf9; primary ink/action #174639; secondary text #4b685b; borders #aacbb6; selection #c8e1d1; progress #4b9670. Use a 1px border, restrained 8-12px radii and no blur, animated wallpaper, or persistent animation. Rounded container geometry is optional if native Calamares makes it fragile.

Headings use Lora medium, body and controls Source Sans 3 regular/medium. Both bundled with OFL licenses. Reference artwork is 1400x900; sizes in the renderer are composition pixels, not mandatory Qt point sizes. Start UI text at 11-12pt, headings 22-28pt. Use fonts installed with the branding package; provide Noto Sans as the localized body fallback, including Arabic. This English concept does not claim Arabic/RTL validation.

Use el-snail-trimmed.png with its preserved transparent background and aspect ratio. Original el-snail-dark.png is also included. Do not redraw El or stretch him. Use the logo on welcome and finish; small branding in the sidebar is enough on forms. Keep the literal tagline in UTF-8: I'm El. ElTo... somewhere

## Calamares integration boundaries

This is a design target, not a tested configuration or stylesheet. Map the background, logo, window/slideshow assets and names through the pinned Calamares version's branding schema. Confirm the actual schema before adding keys. The five PNGs are review references, not screens to ship as flattened backgrounds with fake controls. Use layouts and native controls for forms, labels and buttons. A stylesheet may style those controls, but questionnaire structure/selection logic requires the relevant real module, not CSS alone. No code or config here changes the ISO.

Keep the normal location, keyboard, disk, account and summary steps. The sidebar shows the full journey; the board focuses on five requested checkpoints. The questionnaire screen is a visual overview: gaming and media need distinct optional choices in implementation, and use cases should suggest individual app choices rather than silently select them. Provide package details and resolved download/disk sizes when known, never made-up estimates. More app rows should scroll inside the content region while navigation stays visible. Hardware detection may suggest Normal/Low-effects but never force it. Normal here is an illustrative selection, not a new policy overriding the approved model.

The Review example intentionally has no disk selected, so Install is disabled. A valid real disk plan needs the separate destructive-change confirmation. Never hide data-loss information behind the mint theme. Progress must reflect backend state; expose logs and errors. The illustrated finish appears only after success in real software. Do not promise success, auto-reboot, or cancelability that the backend cannot provide.

## Implementation checks

Keep global stylesheet selectors narrow. Do not replace native focus, check, radio, disabled, error and high-contrast states with color alone. Ensure keyboard order and screen-reader names, 44px-equivalent pointer targets, wrapping and scalable text. Test at 1024x768 and 1366x768 with 100%, 125% and 200% text, long localized strings, RTL and missing font fallback. Let the sidebar collapse or content scroll on short screens. Test contrast against the final rendered Qt palette, especially disabled text and selected rows. No claim that these tests have passed.

Keep this branding separate from actual install validation. First run the dummy questionnaire, then a pinned Calamares build on disposable VM disks, package resolution, install/reboot and error-path checks before including it in an ISO.
