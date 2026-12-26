#!/usr/bin/env python3
"""Generate the ElTo Classic tray/status icon set (scalable/status).

Style: field-note ink lines on a 24px grid - ink outlines, paper/mint fills,
forest accents, gold reserved for state (charging, warnings, badges).
All artwork drawn from scratch; names match what Plasma 6.4 applets request
(plasma-nm connectionicon.cpp, plasma-pa audioicon.cpp, powerdevil
BatteryIcon.qml, plasma-workspace notifications/clipboard applets).
"""
import math, os, sys

INK   = '#1d4032'   # outlines
FOREST= '#285d44'   # primary accents
MINT  = '#dce8cc'   # fills
PAPER = '#f7f7ec'   # fills
GOLD  = '#ac8042'   # state accents
PALE  = '#c1ccb6'   # inactive/off
DANGER= '#b0492f'   # over-volume danger

OUT = sys.argv[1] if len(sys.argv) > 1 else 'source/ElTo-OS/plasma/icons/ElToClassic/scalable/status'
os.makedirs(OUT, exist_ok=True)

def svg(inner):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
            + inner + '</svg>\n')

ST = 'stroke-width="1.5" stroke-linecap="round" fill="none"'

def badge(inner):
    return (f'<g transform="translate(16.6,16.6)">'
            f'<circle r="5" fill="{PAPER}" stroke="{GOLD}" stroke-width="1.3"/>{inner}</g>')

BANG = f'<path d="M -0.85 -3 L 0.85 -3 L 0.5 0.4 L -0.5 0.4 Z M -0.75 1.3 L 0.75 1.3 L 0.75 3 L -0.75 3 Z" fill="{GOLD}"/>'
CROSS = f'<path d="M -2.1 -2.1 L 2.1 2.1 M 2.1 -2.1 L -2.1 2.1" stroke="{GOLD}" stroke-width="1.7" stroke-linecap="round"/>'
LOCK = (f'<rect x="-2.6" y="-0.6" width="5.2" height="3.8" rx="0.9" fill="{GOLD}"/>'
        f'<path d="M -1.6 -0.6 L -1.6 -1.8 A 1.6 1.6 0 0 1 1.6 -1.8 L 1.6 -0.6" stroke="{GOLD}" stroke-width="1.2" fill="none"/>')
SLASH = f'<path d="M 4.6 4.6 L 19.4 19.4" stroke="{GOLD}" stroke-width="1.8" stroke-linecap="round"/>'

def arc(cx, cy, r, a1, a2, col, w='1.5'):
    x1 = cx + r*math.cos(math.radians(a1)); y1 = cy + r*math.sin(math.radians(a1))
    x2 = cx + r*math.cos(math.radians(a2)); y2 = cy + r*math.sin(math.radians(a2))
    return (f'<path d="M {x1:.2f} {y1:.2f} A {r:.2f} {r:.2f} 0 0 1 {x2:.2f} {y2:.2f}" '
            f'stroke="{col}" stroke-width="{w}" stroke-linecap="round" fill="none"/>')

# ---------------------------------------------------------------- wifi ----
def wifi(level, extra=''):
    # level 0..5 (0 = dot hollow, 5 = full signal)
    p = []
    dot_on = level >= 1
    for i, r in enumerate((3.3, 5.7, 8.1)):
        on = level >= i + 2
        col = FOREST if on else PALE
        w = '1.6' if level >= 5 else '1.5'
        p.append(arc(12, 17.8, r, 232, 308, col, w))
    dot = (f'<circle cx="12" cy="17.8" r="1.7" fill="{FOREST}"/>' if dot_on else
           f'<circle cx="12" cy="17.8" r="1.7" fill="none" stroke="{INK}" stroke-width="1.4"/>')
    return svg(''.join(p) + dot + extra)

def wifi_pale(extra=''):
    p = [arc(12, 17.8, r, 232, 308, PALE) for r in (3.3, 5.7, 8.1)]
    dot = f'<circle cx="12" cy="17.8" r="1.7" fill="none" stroke="{PALE}" stroke-width="1.4"/>'
    return svg(''.join(p) + dot + extra)

# ---------------------------------------------------------------- bars ----
def mobile(level, extra=''):
    # 0..5 -> 0..4 filled bars
    p = []
    filled = max(0, level - 1)
    for i, (x, h) in enumerate(((5.2, 4.5), (9.0, 7.2), (12.8, 9.9), (16.6, 12.6))):
        col = FOREST if i < filled else PALE
        p.append(f'<rect x="{x}" y="{18.6-h:.1f}" width="2.7" height="{h}" rx="1.2" fill="{col}"/>')
    return svg(''.join(p) + extra)

# ------------------------------------------------------------ bluetooth ---
def bt(col=FOREST, extra=''):
    g = (f'<path d="M 9 4.6 L 9 19.4" stroke="{INK}" {ST}/>'
         f'<path d="M 9 4.6 L 14.8 8.9 L 9 12 Z" fill="{PAPER}" stroke="{col}" stroke-width="1.5" stroke-linejoin="round"/>'
         f'<path d="M 9 12 L 14.8 15.1 L 9 19.4 Z" fill="{PAPER}" stroke="{col}" stroke-width="1.5" stroke-linejoin="round"/>')
    return svg(g + extra)

# ------------------------------------------------------------- speaker ----
def speaker(level, col=FOREST, extra=''):
    cone = (f'<path d="M 4.2 9.6 L 7.4 9.6 L 12 5.2 L 12 18.8 L 7.4 14.4 L 4.2 14.4 Z" '
            f'fill="{PAPER}" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/>')
    w = ''
    for i, r in enumerate((4.2, 6.9, 9.6)[:max(level, 0)]):
        w += arc(12.6, 12, r, -36, 36, col)
    return svg(cone + w + extra)

# ------------------------------------------------------------- battery ----
def battery(pct, charge=False, missing=False):
    body = (f'<rect x="2.8" y="8.2" width="16.4" height="7.6" rx="2.2" fill="{PAPER}" '
            f'stroke="{INK}" stroke-width="1.5"/>')
    tip = f'<path d="M 19.2 10.6 L 21.2 10.6 L 21.2 13.4 L 19.2 13.4" fill="none" stroke="{INK}" stroke-width="1.4" stroke-linejoin="round"/>'
    if missing:
        return svg(body + tip + f'<text x="11" y="14.4" font-family="DejaVu Sans" font-size="7.5" font-weight="bold" fill="{PALE}" text-anchor="middle">?</text>')
    inner = ''
    if charge:
        fillw = max(2.0, 12.6 * pct / 100)
        inner += f'<rect x="4.7" y="10.1" width="{fillw:.1f}" height="3.8" rx="1.3" fill="{FOREST}"/>' if pct > 0 else ''
        inner += (f'<path d="M 12.9 6.6 L 9.9 11.4 L 11.9 11.4 L 11.1 15.6 L 14.1 10.8 L 12.1 10.8 Z" '
                  f'fill="{GOLD}" stroke="{INK}" stroke-width="0.7" stroke-linejoin="round"/>')
    elif pct >= 100:
        inner = f'<rect x="4.7" y="10.1" width="14.6" height="3.8" rx="1.3" fill="{GOLD}"/>'
    else:
        fillw = max(2.0, 14.6 * pct / 100)
        inner = f'<rect x="4.7" y="10.1" width="{fillw:.1f}" height="3.8" rx="1.3" fill="{FOREST}"/>'
    return svg(body + tip + inner)

# ---------------------------------------------------------------- bell ----
def bell(kind):  # active | inactive | disabled
    dome = (f'<path d="M 7.2 15.8 L 7.2 10.6 C 7.2 7.1 9.3 4.8 12 4.8 C 14.7 4.8 16.8 7.1 16.8 10.6 L 16.8 15.8 '
            f'L 18.7 18.2 L 5.3 18.2 Z" fill="{PAPER}" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/>')
    clap = f'<circle cx="12" cy="19.9" r="1.3" fill="{GOLD}"/>'
    extra = ''
    if kind == 'active':
        extra = f'<circle cx="17.3" cy="6.6" r="2.4" fill="{GOLD}" stroke="{PAPER}" stroke-width="1"/>'
    elif kind == 'disabled':
        extra = SLASH
    return svg(dome + clap + extra)

# ------------------------------------------------------------- others -----
CLIPBOARD = svg(
    f'<rect x="6" y="4.8" width="12" height="15.6" rx="1.9" fill="{PAPER}" stroke="{INK}" stroke-width="1.5"/>'
    f'<rect x="9.1" y="3" width="5.8" height="3.8" rx="1.5" fill="{MINT}" stroke="{INK}" stroke-width="1.4"/>'
    f'<path d="M 9 10.4 L 15 10.4 M 9 13.4 L 15 13.4 M 9 16.4 L 12.6 16.4" stroke="{FOREST}" stroke-width="1.3" stroke-linecap="round"/>')

PRINTER = svg(
    f'<rect x="7" y="3.4" width="10" height="4.6" rx="1" fill="{PAPER}" stroke="{INK}" stroke-width="1.4"/>'
    f'<rect x="3.8" y="8" width="16.4" height="7.8" rx="2" fill="{PAPER}" stroke="{INK}" stroke-width="1.5"/>'
    f'<rect x="7.4" y="12.8" width="9.2" height="7.4" rx="1" fill="{MINT}" stroke="{INK}" stroke-width="1.4"/>'
    f'<path d="M 9.4 15.4 L 14.6 15.4 M 9.4 17.6 L 13.4 17.6" stroke="{FOREST}" stroke-width="1.1" stroke-linecap="round"/>'
    f'<circle cx="17.1" cy="10.9" r="1" fill="{GOLD}"/>')

def updates(kind):  # none | low | high
    circle = f'<circle cx="12" cy="12" r="8.4" fill="{MINT}" stroke="{INK}" stroke-width="1.5"/>'
    if kind == 'none':
        inner = f'<path d="M 8 12.3 L 10.9 15.2 L 16.2 8.7" stroke="{FOREST}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
    else:
        col = GOLD if kind == 'high' else FOREST
        inner = (f'<path d="M 12 16.2 L 12 8.6 M 8.6 12 L 12 8.6 L 15.4 12" stroke="{col}" stroke-width="1.9" '
                 f'stroke-linecap="round" stroke-linejoin="round" fill="none"/>')
    return svg(circle + inner)

def mic(muted=False):
    b = (f'<rect x="9" y="3.4" width="6" height="9.8" rx="3" fill="{PAPER}" stroke="{INK}" stroke-width="1.5"/>'
         f'<path d="M 10.6 7.4 L 13.4 7.4 M 10.6 9.6 L 13.4 9.6" stroke="{FOREST}" stroke-width="1.1" stroke-linecap="round"/>'
         f'<path d="M 6.4 11.2 C 6.4 14.9 8.9 17 12 17 C 15.1 17 17.6 14.9 17.6 11.2" stroke="{INK}" {ST}/>'
         f'<path d="M 12 17 L 12 20.4 M 8.7 20.4 L 15.3 20.4" stroke="{INK}" {ST}/>')
    return svg(b + (SLASH if muted else ''))

def bright(high):
    if high:
        core = f'<circle cx="12" cy="12" r="4.4" fill="{FOREST}" stroke="{INK}" stroke-width="1.4"/>'
        r1, r2 = 7.6, 10.4
    else:
        core = f'<circle cx="12" cy="12" r="4.4" fill="{PAPER}" stroke="{INK}" stroke-width="1.4"/>'
        r1, r2 = 7.6, 9.2
    rays = ''.join(
        f'<line x1="{12+r1*math.cos(math.radians(a)):.1f}" y1="{12+r1*math.sin(math.radians(a)):.1f}" '
        f'x2="{12+r2*math.cos(math.radians(a)):.1f}" y2="{12+r2*math.sin(math.radians(a)):.1f}" '
        f'stroke="{INK}" stroke-width="1.5" stroke-linecap="round"/>' for a in range(0, 360, 45))
    return svg(core + rays)

def nightcolor(on):
    if on:
        moon = (f'<path d="M 14.8 4.2 A 7.6 7.6 0 1 0 19.8 15.4 A 6.2 6.2 0 0 1 14.8 4.2 Z" '
                f'fill="{GOLD}" stroke="{INK}" stroke-width="1.4" stroke-linejoin="round"/>')
        stars = (f'<path d="M 16.6 6.4 L 17.6 6.4 M 17.1 5.9 L 17.1 6.9" stroke="{GOLD}" stroke-width="1" stroke-linecap="round"/>')
        return svg(moon + stars)
    return svg(f'<path d="M 14.8 4.2 A 7.6 7.6 0 1 0 19.8 15.4 A 6.2 6.2 0 0 1 14.8 4.2 Z" '
               f'fill="none" stroke="{PALE}" stroke-width="1.5" stroke-linejoin="round"/>')

PLANE = svg(
    f'<path d="M 10.6 3.2 L 13.4 3.2 L 13.4 8.8 L 20.4 12.6 L 20.4 14.6 L 13.4 12 L 13.4 17.4 '
    f'L 15.6 18.8 L 15.6 20.4 L 12 19.5 L 8.4 20.4 L 8.4 18.8 L 10.6 17.4 L 10.6 12 L 3.6 14.6 '
    f'L 3.6 12.6 L 10.6 8.8 Z" fill="{PAPER}" stroke="{INK}" stroke-width="1.4" stroke-linejoin="round"/>')

PLUG = svg(
    f'<path d="M 5.4 3.2 C 5.4 7.8 8 8.2 8 11" stroke="{INK}" {ST}/>'
    f'<rect x="6.4" y="11" width="11.2" height="9" rx="2" fill="{PAPER}" stroke="{INK}" stroke-width="1.5"/>'
    f'<path d="M 9.4 11 L 9.4 15.6 M 12 11 L 12 15.6 M 14.6 11 L 14.6 15.6" stroke="{FOREST}" stroke-width="1.2" fill="none" stroke-linecap="round"/>')
PLUG_PALE = svg(
    f'<path d="M 5.4 3.2 C 5.4 7.8 8 8.2 8 11" stroke="{PALE}" {ST}/>'
    f'<rect x="6.4" y="11" width="11.2" height="9" rx="2" fill="none" stroke="{PALE}" stroke-width="1.5"/>'
    f'<path d="M 9.4 11 L 9.4 15.6 M 12 11 L 12 15.6 M 14.6 11 L 14.6 15.6" stroke="{PALE}" stroke-width="1.2" fill="none" stroke-linecap="round"/>')

SPEEDO = svg(
    arc(12, 15.6, 7.6, 160, 20, INK) +
    ''.join(f'<line x1="{12+7.6*math.cos(math.radians(a)):.1f}" y1="{15.6+7.6*math.sin(math.radians(a)):.1f}" '
            f'x2="{12+6*math.cos(math.radians(a)):.1f}" y2="{15.6+6*math.sin(math.radians(a)):.1f}" '
            f'stroke="{INK}" stroke-width="1.2" stroke-linecap="round"/>' for a in (170, 135, 90, 45, 10)) +
    f'<path d="M 12 15.6 L 15.4 10.4" stroke="{FOREST}" stroke-width="1.8" stroke-linecap="round"/>'
    f'<circle cx="12" cy="15.6" r="1.6" fill="{FOREST}"/>')

VPNLOCK = svg(
    f'<rect x="5.6" y="10.6" width="12.8" height="9.6" rx="2" fill="{MINT}" stroke="{INK}" stroke-width="1.5"/>'
    f'<path d="M 8.4 10.6 L 8.4 8 A 3.6 3.6 0 0 1 15.6 8 L 15.6 10.6" fill="none" stroke="{INK}" stroke-width="1.5"/>'
    f'<circle cx="12" cy="14.6" r="1.5" fill="{GOLD}"/>'
    f'<path d="M 12 15.6 L 12 17.4" stroke="{GOLD}" stroke-width="1.5" stroke-linecap="round"/>')

KEYBOARD = svg(
    f'<rect x="2.8" y="7" width="18.4" height="10" rx="2.2" fill="{PAPER}" stroke="{INK}" stroke-width="1.5"/>'
    f'<path d="M 6 10 L 8 10 M 10 10 L 12 10 M 14 10 L 16 10 M 18 10 L 18.4 10 M 6 13.8 L 10 13.8 M 12 13.8 L 18 13.8" '
    f'stroke="{FOREST}" stroke-width="1.4" stroke-linecap="round"/>')

FILES = {}
def put(name, content): FILES[name] = content

# wifi levels: nm name -> level
for nm, lvl in (('0', 0), ('20', 2), ('40', 3), ('60', 3), ('80', 4), ('100', 5)):
    pass
WIFI_LVL = {'0': 0, '20': 2, '40': 3, '60': 4, '80': 4, '100': 5}
# finer: 20->dot only(1), 40->1 arc(2), 60->2 arcs(3), 80->2 arcs(3).. use explicit:
WIFI_LVL = {'0': 0, '20': 1, '40': 2, '60': 3, '80': 4, '100': 5}
for nm, lvl in WIFI_LVL.items():
    put(f'network-wireless-{nm}', wifi(lvl))
    put(f'network-wireless-{nm}-limited', wifi(max(lvl, 2), badge(BANG)))
    put(f'network-wireless-{nm}-locked', wifi(max(lvl, 2), badge(LOCK)))
    # tooltip (popup) names
    put(f'network-wireless-connected-{int(nm):02d}', wifi(lvl))
put('network-wireless-available', wifi_pale())
put('network-wireless-disconnected', wifi_pale())
put('network-unavailable', wifi_pale(badge(CROSS)))
put('network-wireless-bluetooth', bt())
put('network-vpn', VPNLOCK)

# mobile bars
MOB_LVL = {'0': 1, '20': 2, '40': 3, '60': 4, '80': 5, '100': 5}
for nm, lvl in MOB_LVL.items():
    put(f'network-mobile-{nm}', mobile(lvl))
put('network-mobile-available', mobile(1))

# wired
put('network-wired-activated', PLUG)
put('network-wired', PLUG)
put('network-wired-available', PLUG_PALE)
put('network-wired-unavailable', PLUG_PALE + '')
put('network-wired-disconnected', PLUG_PALE)

# flight mode
put('network-flightmode-on', PLANE)
put('network-flightmode-off', PLANE)

# volume
put('audio-volume-muted', speaker(-1, extra=CROSS.replace('4.6', '15').replace('19.4', '21') if False else '<path d="M 15.2 9.8 L 20.2 14.8 M 20.2 9.8 L 15.2 14.8" stroke="%s" stroke-width="1.8" stroke-linecap="round"/>' % GOLD))
put('audio-volume-low', speaker(1))
put('audio-volume-medium', speaker(2))
put('audio-volume-high', speaker(3))
put('audio-volume-high-warning', speaker(3, GOLD))
put('audio-volume-high-danger', speaker(3, DANGER))
put('audio-input-microphone', mic())
put('microphone-sensitivity-high', mic())
put('microphone-sensitivity-muted', mic(True))

# battery: 11 levels + charging + profile combos + missing/full
LEVELS = ['000', '010', '020', '030', '040', '050', '060', '070', '080', '090', '100']
PCT = {'000': 3, '010': 10, '020': 20, '030': 30, '040': 40, '050': 50,
       '060': 60, '070': 70, '080': 80, '090': 90, '100': 100}
for lv in LEVELS:
    put(f'battery-{lv}', battery(PCT[lv]))
    put(f'battery-{lv}-charging', battery(PCT[lv], charge=True))
    for prof in ('powersave', 'balanced', 'performance'):
        put(f'battery-{lv}-profile-{prof}', battery(PCT[lv]))
        put(f'battery-{lv}-charging-profile-{prof}', battery(PCT[lv], charge=True))
put('battery-missing', battery(0, missing=True))
put('battery-full', battery(100))
put('battery-full-charging', battery(100, charge=True))

# notifications
put('notification-active', bell('active'))
put('notification-inactive', bell('inactive'))
put('notifications', bell('inactive'))
put('notifications-disabled', bell('disabled'))
put('preferences-system-notifications', bell('inactive'))

# misc status
put('klipper', CLIPBOARD)
put('printer', PRINTER)
put('printer-printing', PRINTER)
put('update-none', updates('none'))
put('update-low', updates('low'))
put('update-high', updates('high'))
put('bluetooth-active', bt())
put('bluetooth-paired', bt(extra=badge('<circle r="1.6" fill="%s"/>' % GOLD)))
put('bluetooth-disabled', bt(PALE, SLASH))
put('preferences-system-bluetooth', bt())
put('redshift-status-on', nightcolor(True))
put('redshift-status-off', nightcolor(False))
put('brightness-high', bright(True))
put('brightness-low', bright(False))
put('video-display-brightness', bright(True))
put('keyboard-brightness-high', bright(True))
put('keyboard-brightness-low', bright(False))
put('speedometer', SPEEDO)
put('input-keyboard', KEYBOARD)

# -symbolic variants of everything that has one
SYMBOLIC = [n for n in list(FILES) if n.startswith(('network-', 'audio-', 'battery', 'notification',
            'klipper', 'printer', 'update-', 'bluetooth', 'preferences-system', 'redshift',
            'brightness', 'video-display', 'keyboard-brightness', 'speedometer', 'microphone'))]
for n in SYMBOLIC:
    put(n + '-symbolic', FILES[n])

for name, content in sorted(FILES.items()):
    with open(os.path.join(OUT, name + '.svg'), 'w') as f:
        f.write(content)
print(len(FILES), 'icons ->', OUT)
