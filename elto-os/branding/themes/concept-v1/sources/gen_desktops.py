#!/usr/bin/env python3
"""Generate ElTo OS theme desktop mockup HTML files (Mono, Aero, Y2K)."""
import os

OUT = "/downloads/themes"

SKELETON = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  html,body {{ width:1920px; height:1080px; overflow:hidden; }}
  body {{
    background:url('{wallpaper}') center/cover no-repeat;
    font-family:'Noto Sans', sans-serif;
    position:relative;
  }}
{css}
</style>
</head>
<body>
{body}
</body>
</html>
"""

FASTFETCH = """<pre><span class="p">mostafa@elto</span> ~ <span class="k">fastfetch</span>
<span class="a">       _______             </span> <span class="k">OS:</span> ElTo OS (Arch Linux)
<span class="a">     / _____ \\            </span> <span class="k">Kernel:</span> 6.12 LTS
<span class="a">    | /     \\ |           </span> <span class="k">DE:</span> KDE Plasma 6 (Wayland)
<span class="a">    | | (_) | |____       </span> <span class="k">Shell:</span> zsh
<span class="a">     \\ \\___/ /____ \\      </span> <span class="k">Theme:</span> {theme}
<span class="a">      \\___________/ /     </span> <span class="k">Locale:</span> ar_EG / en_US
<span class="a">      (_____________)     </span> <span class="k">Uptime:</span> 3 mins</pre>"""

FILE_TILES = [
    ("Documents", '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>'),
    ("Pictures", '<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="1.6"/><path d="M5 18l5-5 3 3 3.5-3.5L21 17"/>'),
    ("Music", '<circle cx="7" cy="17" r="2.5"/><path d="M9.5 17V6l10-2v11"/><circle cx="17" cy="15" r="2.5"/>'),
    ("Projects", '<path d="M8 6l-5 6 5 6M16 6l5 6-5 6M13 4l-2.5 16"/>'),
    ("Downloads", '<path d="M12 4v10m0 0l-4-4m4 4l4-4M4 19h16"/>'),
    ("System", '<rect x="3" y="5" width="18" height="12" rx="2"/><path d="M9 20h6M12 17v3"/>'),
    ("Backups", '<ellipse cx="12" cy="6" rx="8" ry="3"/><path d="M4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>'),
    ("VMs", '<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21h8M12 17v4M7 8l3 2.5L7 13M12 13h5"/>'),
]

DOCK_ICONS = [
    '<circle cx="11" cy="11" r="7"/><path d="M20 20l-4.5-4.5"/>',
    '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18-3-3.5-3-14.5 0-18z"/>',
    '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 9l3 3-3 3M12 15h5"/>',
    '<path d="M6 9h4M8 7v4M15 10h.01M18 12h.01M7 5h10a4 4 0 0 1 4 4v3a4 4 0 0 1-7 2.6L12 14l-2 .6A4 4 0 0 1 3 12V9a4 4 0 0 1 4-4z"/>',
    '<circle cx="12" cy="12" r="3"/><path d="M19 12a7 7 0 0 0-.1-1.2l2-1.5-2-3.4-2.3.9a7 7 0 0 0-2-1.2L14 3h-4l-.5 2.6a7 7 0 0 0-2.1 1.2l-2.3-.9-2 3.4 2 1.5a7 7 0 0 0 0 2.4l-2 1.5 2 3.4 2.3-.9a7 7 0 0 0 2 1.2L10 21h4l.5-2.6a7 7 0 0 0 2.1-1.2l2.3.9 2-3.4-2-1.5c.06-.4.1-.8.1-1.2z"/>',
]

DESK_ICONS = {
    "Computer": '<rect x="4" y="4" width="16" height="11" RX fill="C1" stroke="ST" stroke-width="1.6"/><rect x="6" y="6" width="12" height="7" RX fill="C2"/><rect x="9" y="17" width="6" height="2" fill="C3"/><rect x="6" y="19" width="12" height="2" fill="C3"/>',
    "Files": '<path d="M3 6h7l2 2h9v11H3z" fill="C1" stroke="ST" stroke-width="1.6"/><rect x="5" y="11" width="14" height="2" fill="C2"/>',
    "Internet": '<circle cx="12" cy="12" r="8.5" fill="C1" stroke="ST" stroke-width="1.6"/><path d="M4 10h16M4 14h16M12 3.5c3 3 3 14 0 17-3-3-3-14 0-17z" fill="none" stroke="C2" stroke-width="1.4"/>',
    "Trash": '<path d="M6 7h12l-1.5 13h-9z" fill="C1" stroke="ST" stroke-width="1.6"/><rect x="4" y="4" width="16" height="3" fill="C2" stroke="ST" stroke-width="1.4"/><rect x="10" y="2" width="4" height="2" fill="C2"/>',
}


def tiles_html():
    out = []
    for name, svg in FILE_TILES:
        out.append(f'      <div class="tile"><div class="ic"><svg class="icn" viewBox="0 0 24 24">{svg}</svg></div>{name}</div>')
    return "\n".join(out)


def dock_html(logo_filter_class=""):
    out = ['    <div class="ic logo"><img src="file:///downloads/themes/logo-white.png"></div>', '    <div class="sep"></div>']
    for i, svg in enumerate(DOCK_ICONS):
        out.append(f'    <div class="ic"><svg class="icn" viewBox="0 0 24 24">{svg}</svg></div>')
    return "\n".join(out)


def desk_icons_html(c1, c2, c3, st, rx=""):
    out = []
    for name, tpl in DESK_ICONS.items():
        svg = tpl.replace("C1", c1).replace("C2", c2).replace("C3", c3).replace("ST", st).replace("RX", rx)
        out.append(f'    <div class="di"><div class="ic"><svg class="pix" viewBox="0 0 24 24">{svg}</svg></div><span>{name}</span></div>')
    return "\n".join(out)


# ============ MONO ============
mono_css = """
  body { color:#111111; }
  .topbar {
    position:absolute; top:0; left:0; right:0; height:56px;
    background:#0A0A0A; border-bottom:1px solid #2E2E2E;
    display:flex; align-items:center; padding:0 26px; gap:16px;
  }
  .topbar .logo-box { width:32px; height:32px; background:#FAFAFA; display:flex; align-items:center; justify-content:center; }
  .topbar .logo-box img { width:24px; height:24px; }
  .topbar .app { font-size:15px; font-weight:800; letter-spacing:3px; color:#FAFAFA; text-transform:uppercase; }
  .topbar .menu { font-size:13.5px; font-weight:500; color:#9A9A9A; padding:4px 10px; letter-spacing:0.5px; }
  .topbar .spacer { flex:1; }
  .topbar .clock { font-size:13.5px; font-weight:600; color:#FAFAFA; letter-spacing:1.5px; }
  .topbar .tray { display:flex; gap:10px; align-items:center; margin-left:18px; }
  .tray span { width:10px; height:10px; display:inline-block; border:1.5px solid #FAFAFA; }
  .tray span.a { background:#FAFAFA; }
  .win { position:absolute; background:#FAFAFA; border:1px solid #111111; box-shadow:8px 8px 0 rgba(10,10,10,0.16); }
  .win .titlebar {
    height:40px; display:flex; align-items:center; padding:0 14px; gap:10px;
    background:#FAFAFA; border-bottom:1px solid #111111;
    font-size:13px; font-weight:800; letter-spacing:2px; color:#111111; text-transform:uppercase;
  }
  .win .titlebar .tb-spacer { flex:1; }
  .tbtn { width:20px; height:20px; background:#FAFAFA; border:1.5px solid #111111;
    display:flex; align-items:center; justify-content:center; font-size:11px; font-weight:900; color:#111111; }
  .tbtn.fill { background:#111111; color:#FAFAFA; }
  .term { left:240px; top:150px; width:760px; height:460px; }
  .term .screen { position:absolute; left:14px; right:14px; top:54px; bottom:14px; background:#0A0A0A; }
  .term pre { padding:22px 26px; font-family:'DejaVu Sans Mono', monospace; font-size:15.5px; line-height:1.7; color:#FAFAFA; }
  .term .k { color:#FAFAFA; font-weight:700; }
  .term .p { color:#9A9A9A; }
  .term .a { color:#6E6E6E; }
  .files { right:130px; top:270px; width:620px; height:420px; }
  .files .body { display:grid; grid-template-columns:repeat(4,1fr); gap:28px 18px; padding:30px; }
  .tile { display:flex; flex-direction:column; align-items:center; gap:9px; font-size:12px; font-weight:600; letter-spacing:0.5px; color:#111111; }
  .tile .ic { width:60px; height:60px; display:flex; align-items:center; justify-content:center; border:1.5px solid #111111; background:#FAFAFA; }
  .tile .ic:hover { background:#111111; }
  svg.icn { width:28px; height:28px; stroke:#111111; fill:none; stroke-width:1.7; stroke-linecap:round; stroke-linejoin:round; }
  .dock {
    position:absolute; bottom:24px; left:50%; transform:translateX(-50%);
    height:78px; padding:0 20px; background:#0A0A0A;
    display:flex; align-items:center; gap:14px; border:1px solid #2E2E2E;
  }
  .dock .ic { width:50px; height:50px; display:flex; align-items:center; justify-content:center; border:1.5px solid #4A4A4A; }
  .dock .ic svg.icn { width:25px; height:25px; stroke:#FAFAFA; }
  .dock .ic.logo { background:#FAFAFA; padding:6px; border-color:#FAFAFA; }
  .dock .ic.logo img { width:100%; height:100%; filter:brightness(0); }
  .dock .sep { width:1px; height:38px; background:#4A4A4A; }
  .desk-icons { position:absolute; left:30px; top:100px; display:flex; flex-direction:column; gap:26px; }
  .desk-icons .di { display:flex; flex-direction:column; align-items:center; gap:7px; width:92px; }
  .desk-icons .di .ic { width:48px; height:48px; display:flex; align-items:center; justify-content:center; }
  .desk-icons .di span { font-size:12px; font-weight:700; color:#FAFAFA; letter-spacing:0.5px;
    text-shadow:1px 1px 0 #111, -1px 1px 0 #111, 1px -1px 0 #111, -1px -1px 0 #111; }
  svg.pix { width:42px; height:42px; }
  .caption {
    position:absolute; bottom:26px; right:18px; font-size:12px; font-weight:700;
    color:#FAFAFA; letter-spacing:0.5px; background:#0A0A0A; padding:5px 12px; border:1px solid #2E2E2E;
  }
"""

mono_body = f"""
  <div class="topbar">
    <div class="logo-box"><img src="file:///downloads/themes/logo-dark.png"></div>
    <div class="app">ElTo OS</div>
    <div class="menu">Applications</div>
    <div class="menu">Places</div>
    <div class="menu">System</div>
    <div class="spacer"></div>
    <div class="clock">MON NOV 23 &nbsp; 23:45</div>
    <div class="tray"><span class="a"></span><span></span><span></span></div>
  </div>

  <div class="desk-icons">
{desk_icons_html('#FAFAFA', '#111111', '#FAFAFA', '#111111')}
  </div>

  <div class="win term">
    <div class="titlebar">Konsole &mdash; fastfetch<div class="tb-spacer"></div><div class="tbtn">_</div><div class="tbtn">&#9634;</div><div class="tbtn fill">&#10005;</div></div>
    <div class="screen">
{FASTFETCH.format(theme='Mono')}
    </div>
  </div>

  <div class="win files">
    <div class="titlebar">Dolphin &mdash; Home<div class="tb-spacer"></div><div class="tbtn">_</div><div class="tbtn">&#9634;</div><div class="tbtn fill">&#10005;</div></div>
    <div class="body">
{tiles_html()}
    </div>
  </div>

  <div class="dock">
{dock_html()}
  </div>
  <div class="caption">ElTo OS &middot; Mono &middot; concept art, not a running system</div>
"""

# desk icons for mono need white fill on dark bg? The wallpaper is bright concrete; dark icons ok.

# ============ AERO ============
aero_css = """
  body { color:#12395B; }
  .glass {
    background:linear-gradient(180deg, rgba(255,255,255,0.42), rgba(244,249,252,0.28));
    backdrop-filter:blur(22px) saturate(1.25);
    border:1px solid rgba(255,255,255,0.65);
    box-shadow:0 24px 70px rgba(18,57,91,0.25), inset 0 1px 0 rgba(255,255,255,0.8);
  }
  .topbar {
    position:absolute; top:12px; left:50%; transform:translateX(-50%);
    width:1860px; height:52px; border-radius:14px;
    display:flex; align-items:center; padding:0 16px; gap:14px;
  }
  .topbar .logo-box { width:34px; height:34px; border-radius:10px;
    background:linear-gradient(145deg, #3E9BD6, #12395B);
    display:flex; align-items:center; justify-content:center;
    box-shadow:inset 0 1px 0 rgba(255,255,255,0.5), 0 2px 8px rgba(18,57,91,0.3); }
  .topbar .logo-box img { width:26px; height:26px; }
  .topbar .app { font-size:15.5px; font-weight:700; color:#12395B; letter-spacing:0.5px; text-shadow:0 1px 0 rgba(255,255,255,0.6); }
  .topbar .menu { font-size:13.5px; font-weight:600; color:#2B5877; padding:4px 10px; }
  .topbar .spacer { flex:1; }
  .topbar .clock { font-size:13.5px; font-weight:600; color:#12395B; letter-spacing:0.5px; }
  .topbar .tray { display:flex; gap:9px; align-items:center; margin-left:14px; }
  .tray span { width:11px; height:11px; border-radius:50%; display:inline-block;
    background:radial-gradient(circle at 35% 30%, #FFFFFF, #8FCDEE 55%, #3E9BD6);
    box-shadow:0 1px 4px rgba(18,57,91,0.35); }
  .tray span.dim { background:radial-gradient(circle at 35% 30%, #FFFFFF, #C9D4DD 60%, #9FB3C2); }
  .win { position:absolute; border-radius:14px; overflow:hidden; }
  .win .titlebar {
    height:42px; display:flex; align-items:center; padding:0 14px; gap:10px;
    background:linear-gradient(180deg, rgba(255,255,255,0.55), rgba(255,255,255,0.12));
    border-bottom:1px solid rgba(255,255,255,0.5);
    font-size:13px; font-weight:700; color:#12395B; text-shadow:0 1px 0 rgba(255,255,255,0.7);
  }
  .win .titlebar .tb-spacer { flex:1; }
  .tbtn { width:24px; height:20px; border-radius:6px;
    background:linear-gradient(180deg, rgba(255,255,255,0.85), rgba(201,212,221,0.6));
    border:1px solid rgba(18,57,91,0.25);
    display:flex; align-items:center; justify-content:center; font-size:10.5px; font-weight:900; color:#12395B;
    box-shadow:inset 0 1px 0 rgba(255,255,255,0.9); }
  .tbtn.close { background:linear-gradient(180deg, #F2A9A0, #D96A5E); color:#FFFFFF; border-color:rgba(123,30,20,0.3); text-shadow:none; }
  .term { left:240px; top:140px; width:760px; height:460px; }
  .term .screen { position:absolute; left:14px; right:14px; top:56px; bottom:14px; border-radius:10px;
    background:linear-gradient(180deg, rgba(18,57,91,0.88), rgba(10,32,52,0.9));
    border:1px solid rgba(255,255,255,0.25); box-shadow:inset 0 1px 0 rgba(255,255,255,0.15); }
  .term pre { padding:22px 26px; font-family:'DejaVu Sans Mono', monospace; font-size:15.5px; line-height:1.7; color:#F4F9FC; }
  .term .k { color:#8FCDEE; font-weight:700; }
  .term .p { color:#59C2C9; }
  .term .a { color:#6FA8C9; }
  .files { right:130px; top:270px; width:620px; height:420px; }
  .files .body { display:grid; grid-template-columns:repeat(4,1fr); gap:26px 18px; padding:30px; }
  .tile { display:flex; flex-direction:column; align-items:center; gap:9px; font-size:12px; font-weight:600; color:#12395B; }
  .tile .ic { width:60px; height:60px; border-radius:14px; display:flex; align-items:center; justify-content:center;
    background:linear-gradient(145deg, rgba(255,255,255,0.75), rgba(143,205,238,0.35));
    border:1px solid rgba(255,255,255,0.8);
    box-shadow:inset 0 1px 0 rgba(255,255,255,0.9), 0 4px 12px rgba(18,57,91,0.18); }
  svg.icn { width:28px; height:28px; stroke:#2B6A94; fill:none; stroke-width:1.8; stroke-linecap:round; stroke-linejoin:round; }
  .dock {
    position:absolute; bottom:22px; left:50%; transform:translateX(-50%);
    height:78px; border-radius:22px; padding:0 20px;
    display:flex; align-items:center; gap:14px;
  }
  .dock .ic { width:50px; height:50px; border-radius:14px; display:flex; align-items:center; justify-content:center;
    background:linear-gradient(145deg, rgba(255,255,255,0.8), rgba(143,205,238,0.4));
    border:1px solid rgba(255,255,255,0.85);
    box-shadow:inset 0 1px 0 rgba(255,255,255,0.95), 0 4px 12px rgba(18,57,91,0.2); }
  .dock .ic svg.icn { width:25px; height:25px; }
  .dock .ic.logo { background:linear-gradient(145deg, #3E9BD6, #12395B); padding:6px; }
  .dock .ic.logo img { width:100%; height:100%; }
  .dock .sep { width:1px; height:38px; background:rgba(255,255,255,0.6); }
  .desk-icons { position:absolute; left:30px; top:100px; display:flex; flex-direction:column; gap:26px; }
  .desk-icons .di { display:flex; flex-direction:column; align-items:center; gap:7px; width:92px; }
  .desk-icons .di .ic { width:48px; height:48px; display:flex; align-items:center; justify-content:center; }
  .desk-icons .di span { font-size:12px; font-weight:700; color:#12395B; letter-spacing:0.3px;
    text-shadow:0 1px 0 rgba(255,255,255,0.85), 0 0 8px rgba(255,255,255,0.6); }
  svg.pix { width:42px; height:42px; }
  .caption {
    position:absolute; bottom:26px; right:18px; font-size:12px; font-weight:700; border-radius:10px;
    color:#12395B; letter-spacing:0.4px; padding:6px 12px;
    background:linear-gradient(180deg, rgba(255,255,255,0.5), rgba(244,249,252,0.35));
    backdrop-filter:blur(14px); border:1px solid rgba(255,255,255,0.65);
  }
"""

aero_body = f"""
  <div class="topbar glass">
    <div class="logo-box"><img src="file:///downloads/themes/logo-white.png"></div>
    <div class="app">ElTo OS</div>
    <div class="menu">Applications</div>
    <div class="menu">Places</div>
    <div class="menu">System</div>
    <div class="spacer"></div>
    <div class="clock">Mon Nov 23 &nbsp; 11:45 PM</div>
    <div class="tray"><span></span><span class="dim"></span><span class="dim"></span></div>
  </div>

  <div class="desk-icons">
{desk_icons_html('#3E9BD6', '#CFE9F6', '#C9D4DD', '#12395B', 'rx="2"')}
  </div>

  <div class="win term glass">
    <div class="titlebar">Konsole &mdash; fastfetch<div class="tb-spacer"></div><div class="tbtn">_</div><div class="tbtn">&#9634;</div><div class="tbtn close">&#10005;</div></div>
    <div class="screen">
{FASTFETCH.format(theme='Aero Glass')}
    </div>
  </div>

  <div class="win files glass">
    <div class="titlebar">Dolphin &mdash; Home<div class="tb-spacer"></div><div class="tbtn">_</div><div class="tbtn">&#9634;</div><div class="tbtn close">&#10005;</div></div>
    <div class="body">
{tiles_html()}
    </div>
  </div>

  <div class="dock glass">
{dock_html()}
  </div>
  <div class="caption">ElTo OS &middot; Aero &middot; concept art, not a running system</div>
"""

# ============ Y2K ============
y2k_css = """
  body { color:#EDEFF7; }
  .glassy {
    background:linear-gradient(160deg, rgba(30,30,60,0.62), rgba(18,18,43,0.55));
    backdrop-filter:blur(20px) saturate(1.4);
    border:1px solid rgba(159,176,209,0.45);
    box-shadow:0 0 0 1px rgba(61,90,254,0.18), 0 24px 70px rgba(0,0,10,0.5), inset 0 1px 0 rgba(255,255,255,0.22);
  }
  .topbar {
    position:absolute; top:12px; left:50%; transform:translateX(-50%);
    width:1860px; height:52px; border-radius:16px;
    display:flex; align-items:center; padding:0 16px; gap:14px;
  }
  .topbar .logo-box { width:34px; height:34px; border-radius:11px;
    background:linear-gradient(145deg, #40E0D0, #3D5AFE 60%, #9B5DE5);
    display:flex; align-items:center; justify-content:center;
    box-shadow:0 0 14px rgba(64,224,208,0.45), inset 0 1px 0 rgba(255,255,255,0.5); }
  .topbar .logo-box img { width:26px; height:26px; }
  .topbar .app { font-size:15.5px; font-weight:800; letter-spacing:1px;
    background:linear-gradient(90deg, #40E0D0, #8FB8FF, #C9A9F5);
    -webkit-background-clip:text; background-clip:text; color:transparent; }
  .topbar .menu { font-size:13.5px; font-weight:600; color:#AEB8D8; padding:4px 10px; }
  .topbar .spacer { flex:1; }
  .topbar .clock { font-size:13.5px; font-weight:700; color:#40E0D0; letter-spacing:1px; }
  .topbar .tray { display:flex; gap:9px; align-items:center; margin-left:14px; }
  .tray span { width:11px; height:11px; border-radius:50%; display:inline-block;
    background:radial-gradient(circle at 35% 30%, #FFFFFF, #40E0D0 55%, #3D5AFE);
    box-shadow:0 0 8px rgba(64,224,208,0.6); }
  .tray span.dim { background:radial-gradient(circle at 35% 30%, #E8ECF5, #9FB3C2 60%, #5A6478); box-shadow:none; }
  .win { position:absolute; border-radius:16px; overflow:hidden; }
  .win .titlebar {
    height:42px; display:flex; align-items:center; padding:0 14px; gap:10px;
    background:linear-gradient(180deg, rgba(200,204,212,0.22), rgba(200,204,212,0.06));
    border-bottom:1px solid rgba(159,176,209,0.3);
    font-size:13px; font-weight:700; letter-spacing:0.6px; color:#EDEFF7;
    text-shadow:0 0 10px rgba(64,224,208,0.35);
  }
  .win .titlebar .tb-spacer { flex:1; }
  .tbtn { width:24px; height:20px; border-radius:7px;
    background:linear-gradient(180deg, rgba(255,255,255,0.28), rgba(159,176,209,0.12));
    border:1px solid rgba(159,176,209,0.5);
    display:flex; align-items:center; justify-content:center; font-size:10.5px; font-weight:900; color:#EDEFF7; }
  .tbtn.close { background:linear-gradient(180deg, #B06FE0, #7A3EC8); border-color:rgba(214,182,255,0.55); }
  .term { left:240px; top:140px; width:760px; height:460px; }
  .term .screen { position:absolute; left:14px; right:14px; top:56px; bottom:14px; border-radius:12px;
    background:linear-gradient(180deg, rgba(10,10,28,0.92), rgba(18,18,43,0.94));
    border:1px solid rgba(64,224,208,0.3);
    box-shadow:inset 0 0 24px rgba(61,90,254,0.15); }
  .term pre { padding:22px 26px; font-family:'DejaVu Sans Mono', monospace; font-size:15.5px; line-height:1.7; color:#EDEFF7; }
  .term .k { color:#40E0D0; font-weight:700; }
  .term .p { color:#C9A9F5; }
  .term .a { color:#8FB8FF; }
  .files { right:130px; top:270px; width:620px; height:420px; }
  .files .body { display:grid; grid-template-columns:repeat(4,1fr); gap:26px 18px; padding:30px; }
  .tile { display:flex; flex-direction:column; align-items:center; gap:9px; font-size:12px; font-weight:600; color:#C6Cde4; }
  .tile .ic { width:60px; height:60px; border-radius:16px; display:flex; align-items:center; justify-content:center;
    background:linear-gradient(145deg, rgba(255,255,255,0.16), rgba(61,90,254,0.12));
    border:1px solid rgba(159,176,209,0.5);
    box-shadow:inset 0 1px 0 rgba(255,255,255,0.25), 0 0 14px rgba(64,224,208,0.18); }
  svg.icn { width:28px; height:28px; stroke:#40E0D0; fill:none; stroke-width:1.8; stroke-linecap:round; stroke-linejoin:round; }
  .dock {
    position:absolute; bottom:22px; left:50%; transform:translateX(-50%);
    height:78px; border-radius:24px; padding:0 20px;
    display:flex; align-items:center; gap:14px;
  }
  .dock .ic { width:50px; height:50px; border-radius:15px; display:flex; align-items:center; justify-content:center;
    background:linear-gradient(145deg, rgba(255,255,255,0.18), rgba(61,90,254,0.14));
    border:1px solid rgba(159,176,209,0.55);
    box-shadow:inset 0 1px 0 rgba(255,255,255,0.28), 0 0 12px rgba(64,224,208,0.2); }
  .dock .ic svg.icn { width:25px; height:25px; }
  .dock .ic.logo { background:linear-gradient(145deg, #40E0D0, #3D5AFE 60%, #9B5DE5); padding:6px;
    box-shadow:0 0 16px rgba(64,224,208,0.5); }
  .dock .ic.logo img { width:100%; height:100%; }
  .dock .sep { width:1px; height:38px; background:rgba(159,176,209,0.4); }
  .desk-icons { position:absolute; left:30px; top:100px; display:flex; flex-direction:column; gap:26px; }
  .desk-icons .di { display:flex; flex-direction:column; align-items:center; gap:7px; width:92px; }
  .desk-icons .di .ic { width:48px; height:48px; display:flex; align-items:center; justify-content:center; }
  .desk-icons .di span { font-size:12px; font-weight:700; color:#EDEFF7; letter-spacing:0.3px;
    text-shadow:0 0 8px rgba(18,18,43,0.9), 1px 1px 0 #12122B; }
  svg.pix { width:42px; height:42px; }
  .caption {
    position:absolute; bottom:26px; right:18px; font-size:12px; font-weight:700; border-radius:12px;
    color:#EDEFF7; letter-spacing:0.4px; padding:6px 12px;
    background:linear-gradient(160deg, rgba(30,30,60,0.7), rgba(18,18,43,0.6));
    backdrop-filter:blur(14px); border:1px solid rgba(159,176,209,0.45);
  }
"""

y2k_body = f"""
  <div class="topbar glassy">
    <div class="logo-box"><img src="file:///downloads/themes/logo-white.png"></div>
    <div class="app">ElTo OS</div>
    <div class="menu">Applications</div>
    <div class="menu">Places</div>
    <div class="menu">System</div>
    <div class="spacer"></div>
    <div class="clock">MON NOV 23 &nbsp; 23:45</div>
    <div class="tray"><span></span><span class="dim"></span><span class="dim"></span></div>
  </div>

  <div class="desk-icons">
{desk_icons_html('#3D5AFE', '#40E0D0', '#C8CCD4', '#12122B', 'rx="3"')}
  </div>

  <div class="win term glassy">
    <div class="titlebar">Konsole &mdash; fastfetch<div class="tb-spacer"></div><div class="tbtn">_</div><div class="tbtn">&#9634;</div><div class="tbtn close">&#10005;</div></div>
    <div class="screen">
{FASTFETCH.format(theme='Y2K')}
    </div>
  </div>

  <div class="win files glassy">
    <div class="titlebar">Dolphin &mdash; Home<div class="tb-spacer"></div><div class="tbtn">_</div><div class="tbtn">&#9634;</div><div class="tbtn close">&#10005;</div></div>
    <div class="body">
{tiles_html()}
    </div>
  </div>

  <div class="dock glassy">
{dock_html()}
  </div>
  <div class="caption">ElTo OS &middot; Y2K &middot; concept art, not a running system</div>
"""

# ============ 95 (faithful classic) ============
n95_css = """
  body { color:#000000; }
  .bv { border:2px solid; border-color:#FFFFFF #555555 #555555 #FFFFFF; }
  .bvi { border:2px solid; border-color:#555555 #FFFFFF #FFFFFF #555555; }
  .topbar {
    position:absolute; top:0; left:0; right:0; height:48px;
    background:#C6C6C6; border-bottom:2px solid; border-color:#FFFFFF #555 #555 #fff;
    display:flex; align-items:center; padding:0 10px; gap:10px;
  }
  .topbar .start { display:flex; align-items:center; gap:8px; background:#C6C6C6; padding:4px 12px;
    border:2px solid; border-color:#FFFFFF #555555 #555555 #FFFFFF; }
  .topbar .start img { width:22px; height:22px; }
  .topbar .start b { font-size:14px; font-weight:900; color:#000; letter-spacing:0.5px; }
  .topbar .task { font-size:12.5px; font-weight:700; color:#000; background:#C6C6C6; padding:6px 14px;
    border:2px solid; border-color:#555555 #FFFFFF #FFFFFF #555555; }
  .topbar .spacer { flex:1; }
  .topbar .clock { font-size:12.5px; font-weight:700; color:#000; padding:6px 12px;
    border:2px solid; border-color:#555555 #FFFFFF #FFFFFF #555555; }
  .win { position:absolute; background:#C6C6C6; padding:3px; }
  .win .titlebar {
    height:30px; display:flex; align-items:center; padding:0 6px; gap:8px;
    background:linear-gradient(90deg, #000080, #1084D0);
    font-size:12.5px; font-weight:800; color:#FFFFFF; letter-spacing:0.3px;
  }
  .win .titlebar .tb-spacer { flex:1; }
  .tbtn { width:20px; height:18px; background:#C6C6C6;
    border:2px solid; border-color:#FFFFFF #555555 #555555 #FFFFFF;
    display:flex; align-items:center; justify-content:center; font-size:10px; font-weight:900; color:#000; }
  .win .inner { background:#FFFFFF; margin:3px; }
  .term { left:240px; top:150px; width:760px; height:470px; }
  .term .screen { height:384px; background:#0A0A0A; }
  .term pre { padding:20px 24px; font-family:'DejaVu Sans Mono', monospace; font-size:15px; line-height:1.65; color:#C0C0C0; }
  .term .k { color:#FFFF55; font-weight:700; }
  .term .p { color:#55FFFF; }
  .term .a { color:#00AAAA; }
  .files { right:130px; top:280px; width:620px; height:430px; }
  .files .body { display:grid; grid-template-columns:repeat(4,1fr); gap:24px 16px; padding:26px; background:#FFFFFF; }
  .tile { display:flex; flex-direction:column; align-items:center; gap:8px; font-size:11.5px; font-weight:600; color:#000; }
  .tile .ic { width:56px; height:56px; display:flex; align-items:center; justify-content:center; }
  svg.icn { width:40px; height:40px; stroke:none; fill:none; }
  .dock {
    position:absolute; bottom:0; left:0; right:0; height:52px;
    background:#C6C6C6; border-top:2px solid #FFFFFF;
    display:flex; align-items:center; padding:0 10px; gap:10px;
  }
  .dock .ic { width:38px; height:38px; display:flex; align-items:center; justify-content:center;
    border:2px solid; border-color:#FFFFFF #555555 #555555 #FFFFFF; background:#C6C6C6; }
  .dock .ic svg.icn { width:24px; height:24px; }
  .dock .ic.logo { padding:3px; }
  .dock .ic.logo img { width:100%; height:100%; }
  .dock .sep { width:2px; height:34px; background:#555; border-right:2px solid #FFF; }
  .dock .dlabel { font-size:12px; font-weight:700; color:#000; margin-right:6px; }
  .desk-icons { position:absolute; left:26px; top:84px; display:flex; flex-direction:column; gap:24px; }
  .desk-icons .di { display:flex; flex-direction:column; align-items:center; gap:6px; width:92px; }
  .desk-icons .di .ic { width:46px; height:46px; display:flex; align-items:center; justify-content:center; }
  .desk-icons .di span { font-size:12px; font-weight:700; color:#FFFFFF;
    text-shadow:1px 1px 0 #000, -1px 1px 0 #000, 1px -1px 0 #000, -1px -1px 0 #000; }
  svg.pix { width:42px; height:42px; shape-rendering:crispEdges; }
  .caption {
    position:absolute; bottom:64px; right:14px; font-size:12px; font-weight:700;
    color:#000; background:#C6C6C6; padding:5px 12px;
    border:2px solid; border-color:#FFFFFF #555555 #555555 #FFFFFF;
  }
"""

n95_tiles = [
    ("Documents", '<path d="M3 6h7l2 2h9v11H3z" fill="#FFD866" stroke="#000" stroke-width="1.4"/>'),
    ("Pictures", '<rect x="3" y="5" width="18" height="14" fill="#55FFFF" stroke="#000" stroke-width="1.4"/><circle cx="9" cy="10" r="2" fill="#FFFF55" stroke="#000"/><path d="M4 18l6-6 4 4 3-3 3 3z" fill="#00AA00" stroke="#000" stroke-width="1"/>'),
    ("Music", '<rect x="6" y="4" width="12" height="16" fill="#FF55FF" stroke="#000" stroke-width="1.4"/><circle cx="12" cy="10" r="3.4" fill="#FFF" stroke="#000"/><circle cx="12" cy="10" r="1" fill="#000"/>'),
    ("Projects", '<rect x="4" y="4" width="16" height="16" fill="#C0C0C0" stroke="#000" stroke-width="1.4"/><path d="M8 9l-3 3 3 3M16 9l3 3-3 3" stroke="#000080" stroke-width="2" fill="none"/>'),
    ("Downloads", '<rect x="5" y="4" width="14" height="16" fill="#C0C0C0" stroke="#000" stroke-width="1.4"/><path d="M12 7v7M8.5 11l3.5 3.5L15.5 11" stroke="#000080" stroke-width="2" fill="none"/>'),
    ("System", '<rect x="4" y="4" width="16" height="11" fill="#C0C0C0" stroke="#000" stroke-width="1.4"/><rect x="6" y="6" width="12" height="7" fill="#008080"/><rect x="9" y="17" width="6" height="3" fill="#C0C0C0" stroke="#000"/>'),
    ("Backups", '<ellipse cx="12" cy="6" rx="8" ry="3" fill="#FFFF55" stroke="#000" stroke-width="1.4"/><path d="M4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6" fill="#FFD866" stroke="#000" stroke-width="1.4"/>'),
    ("VMs", '<rect x="3" y="4" width="18" height="13" fill="#C0C0C0" stroke="#000" stroke-width="1.4"/><path d="M7 8l3 2.5L7 13M12 13h5" stroke="#000080" stroke-width="2" fill="none"/><rect x="8" y="19" width="8" height="2" fill="#C0C0C0" stroke="#000"/>'),
]

def tiles95_html():
    out = []
    for name, svg in n95_tiles:
        out.append(f'      <div class="tile"><div class="ic"><svg class="icn" viewBox="0 0 24 24">{svg}</svg></div>{name}</div>')
    return "\n".join(out)

n95_dock = [
    '<circle cx="11" cy="11" r="6.5" fill="#FFFF55" stroke="#000" stroke-width="1.6"/><path d="M15.5 15.5L20 20" stroke="#000" stroke-width="2"/>',
    '<circle cx="12" cy="12" r="8.5" fill="#008080" stroke="#000" stroke-width="1.6"/><path d="M4 10h16M4 14h16M12 3.5c3 3 3 14 0 17-3-3-3-14 0-17z" fill="none" stroke="#FFF" stroke-width="1.3"/>',
    '<path d="M3 6h7l2 2h9v11H3z" fill="#FFD866" stroke="#000" stroke-width="1.6"/>',
    '<rect x="3" y="4" width="18" height="14" fill="#0A0A0A" stroke="#000" stroke-width="1.6"/><path d="M7 9l3 3-3 3M12 15h5" stroke="#55FF55" stroke-width="2" fill="none"/>',
    '<rect x="4" y="5" width="16" height="14" fill="#C0C0C0" stroke="#000" stroke-width="1.6"/><circle cx="9" cy="11" r="2" fill="#FF55FF"/><circle cx="15" cy="11" r="2" fill="#55FFFF"/><path d="M7 16h10" stroke="#000" stroke-width="1.6"/>',
    '<circle cx="12" cy="12" r="4" fill="#C0C0C0" stroke="#000" stroke-width="1.6"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3M6 6l2 2M16 16l2 2M18 6l-2 2M8 16l-2 2" stroke="#000" stroke-width="1.8"/>',
]

def dock95_html():
    out = ['    <div class="ic logo"><img src="file:///downloads/themes/logo-mint.png"></div>', '    <div class="sep"></div>']
    for svg in n95_dock:
        out.append(f'    <div class="ic"><svg class="icn" viewBox="0 0 24 24">{svg}</svg></div>')
    out.append('    <div class="sep"></div>')
    out.append('    <div class="dlabel">ElTo 95</div>')
    return "\n".join(out)

n95_body = f"""
  <div class="topbar">
    <div class="start"><img src="file:///downloads/themes/logo-mint.png"><b>Start</b></div>
    <div class="task">Konsole</div>
    <div class="task">Dolphin</div>
    <div class="spacer"></div>
    <div class="clock">11:45 PM</div>
  </div>

  <div class="desk-icons">
{desk_icons_html('#FFD866', '#000080', '#C0C0C0', '#000000')}
  </div>

  <div class="win term bv">
    <div class="titlebar">Konsole - fastfetch<div class="tb-spacer"></div><div class="tbtn">_</div><div class="tbtn">&#9634;</div><div class="tbtn">&#10005;</div></div>
    <div class="inner"><div class="screen">
{FASTFETCH.format(theme='95 (classic)')}
    </div></div>
  </div>

  <div class="win files bv">
    <div class="titlebar">Dolphin - Home<div class="tb-spacer"></div><div class="tbtn">_</div><div class="tbtn">&#9634;</div><div class="tbtn">&#10005;</div></div>
    <div class="inner"><div class="body">
{tiles95_html()}
    </div></div>
  </div>

  <div class="dock">
{dock95_html()}
  </div>
  <div class="caption">ElTo OS &middot; 95 &middot; concept art, not a running system</div>
"""

# ============ RETRO AERO (glossy candy) ============
raero_css = """
  body { color:#12395B; }
  .pinstripe { background-image:repeating-linear-gradient(0deg, rgba(255,255,255,0.55) 0 2px, rgba(210,235,248,0.55) 2px 4px); }
  .topbar {
    position:absolute; top:10px; left:50%; transform:translateX(-50%);
    width:1860px; height:54px; border-radius:27px;
    background:linear-gradient(180deg, rgba(255,255,255,0.92), rgba(215,238,250,0.82));
    border:1px solid rgba(255,255,255,0.9);
    box-shadow:0 8px 24px rgba(62,155,214,0.25), inset 0 1px 0 #FFF;
    display:flex; align-items:center; padding:0 14px; gap:14px;
  }
  .topbar .logo-box { width:36px; height:36px; border-radius:50%;
    background:linear-gradient(180deg, #7ED3F7 0%, #3EA9F5 45%, #1B6FD4 55%, #4FA8EC 100%);
    display:flex; align-items:center; justify-content:center;
    box-shadow:inset 0 2px 3px rgba(255,255,255,0.8), inset 0 -2px 4px rgba(10,60,120,0.35), 0 2px 6px rgba(27,111,212,0.4); }
  .topbar .logo-box img { width:26px; height:26px; }
  .topbar .app { font-size:16px; font-weight:800; color:#1B6FD4; text-shadow:0 1px 0 #FFF; letter-spacing:0.5px; }
  .topbar .menu { font-size:13.5px; font-weight:700; color:#3E7BB0; padding:4px 10px; }
  .topbar .spacer { flex:1; }
  .topbar .clock { font-size:13.5px; font-weight:700; color:#1B6FD4; }
  .topbar .tray { display:flex; gap:9px; align-items:center; margin-left:12px; }
  .tray span { width:14px; height:14px; border-radius:50%; display:inline-block;
    box-shadow:inset 0 2px 2px rgba(255,255,255,0.85), inset 0 -2px 3px rgba(0,0,0,0.18), 0 1px 3px rgba(0,0,0,0.2); }
  .tray span.a { background:radial-gradient(circle at 35% 28%, #DFF6FF, #3EA9F5 60%, #1B6FD4); }
  .tray span.b { background:radial-gradient(circle at 35% 28%, #EAFBE7, #7ED957 60%, #3E9B2E); }
  .tray span.c { background:radial-gradient(circle at 35% 28%, #FFE9F3, #F06EA8 60%, #C23A7B); }
  .win {
    position:absolute; border-radius:18px; overflow:hidden;
    background:linear-gradient(180deg, #FDFEFF, #EAF6FD);
    border:1px solid rgba(27,111,212,0.35);
    box-shadow:0 24px 60px rgba(27,111,212,0.3), inset 0 1px 0 #FFF;
  }
  .win .titlebar {
    height:44px; display:flex; align-items:center; padding:0 14px; gap:10px;
    background:linear-gradient(180deg, #8FDAF8 0%, #3EA9F5 45%, #1B6FD4 55%, #5FB3EF 100%);
    border-bottom:1px solid rgba(255,255,255,0.6);
    font-size:13.5px; font-weight:800; color:#FFFFFF; text-shadow:0 1px 2px rgba(10,60,120,0.5);
  }
  .win .titlebar .tb-spacer { flex:1; }
  .tbtn { width:22px; height:22px; border-radius:50%;
    display:flex; align-items:center; justify-content:center; font-size:10px; font-weight:900; color:#FFF;
    text-shadow:0 1px 1px rgba(0,0,0,0.3);
    box-shadow:inset 0 2px 2px rgba(255,255,255,0.7), inset 0 -2px 3px rgba(0,0,0,0.22), 0 1px 3px rgba(0,0,0,0.25);
    border:1px solid rgba(255,255,255,0.5); }
  .tbtn.b1 { background:radial-gradient(circle at 35% 28%, #EAFBE7, #7ED957 60%, #3E9B2E); }
  .tbtn.b2 { background:radial-gradient(circle at 35% 28%, #FFF7DC, #FFC93F 60%, #D89B12); }
  .tbtn.b3 { background:radial-gradient(circle at 35% 28%, #FFE1E1, #F06E6E 60%, #C23A3A); }
  .term { left:240px; top:140px; width:760px; height:460px; }
  .term .screen { position:absolute; left:14px; right:14px; top:58px; bottom:14px; border-radius:12px;
    background:linear-gradient(180deg, #0E2A45, #12395B); border:1px solid rgba(255,255,255,0.3);
    box-shadow:inset 0 2px 8px rgba(0,0,0,0.4); }
  .term pre { padding:22px 26px; font-family:'DejaVu Sans Mono', monospace; font-size:15.5px; line-height:1.7; color:#EAF6FD; }
  .term .k { color:#7ED3F7; font-weight:700; }
  .term .p { color:#9BE89B; }
  .term .a { color:#6FA8C9; }
  .files { right:130px; top:270px; width:620px; height:420px; }
  .files .body { display:grid; grid-template-columns:repeat(4,1fr); gap:26px 18px; padding:30px; }
  .tile { display:flex; flex-direction:column; align-items:center; gap:9px; font-size:12px; font-weight:700; color:#1B4F7A; }
  .tile .ic { width:60px; height:60px; border-radius:16px; display:flex; align-items:center; justify-content:center;
    box-shadow:inset 0 2px 3px rgba(255,255,255,0.8), inset 0 -3px 5px rgba(0,40,90,0.15), 0 3px 8px rgba(27,111,212,0.25);
    border:1px solid rgba(255,255,255,0.7); }
  .tile:nth-child(4n+1) .ic { background:linear-gradient(180deg, #D8F1FD, #7EC8F0 55%, #3EA9F5); }
  .tile:nth-child(4n+2) .ic { background:linear-gradient(180deg, #EAFBE7, #9BE89B 55%, #4FBB4A); }
  .tile:nth-child(4n+3) .ic { background:linear-gradient(180deg, #FFF3D9, #FFD93F 55%, #F0A83E); }
  .tile:nth-child(4n+4) .ic { background:linear-gradient(180deg, #FFE9F3, #F5A8CB 55%, #E06EA0); }
  svg.icn { width:28px; height:28px; stroke:#FFFFFF; fill:none; stroke-width:2; stroke-linecap:round; stroke-linejoin:round;
    filter:drop-shadow(0 1px 1px rgba(0,40,90,0.35)); }
  .dock {
    position:absolute; bottom:20px; left:50%; transform:translateX(-50%);
    height:82px; border-radius:41px; padding:0 22px;
    background:linear-gradient(180deg, rgba(255,255,255,0.9), rgba(205,235,250,0.8));
    border:1px solid rgba(255,255,255,0.9);
    box-shadow:0 14px 34px rgba(27,111,212,0.3), inset 0 1px 0 #FFF;
    display:flex; align-items:center; gap:14px;
  }
  .dock .ic { width:52px; height:52px; border-radius:50%; display:flex; align-items:center; justify-content:center;
    box-shadow:inset 0 2px 3px rgba(255,255,255,0.85), inset 0 -3px 5px rgba(0,40,90,0.18), 0 3px 8px rgba(27,111,212,0.3);
    border:1px solid rgba(255,255,255,0.7); }
  .dock .ic svg.icn { width:25px; height:25px; }
  .dock .ic.logo { background:linear-gradient(180deg, #7ED3F7 0%, #3EA9F5 45%, #1B6FD4 55%, #4FA8EC 100%); padding:7px; }
  .dock .ic.logo img { width:100%; height:100%; }
  .dock .d1 { background:linear-gradient(180deg, #EAFBE7, #7ED957 55%, #3E9B2E); }
  .dock .d2 { background:linear-gradient(180deg, #D8F1FD, #5FB8F0 55%, #2E7BC2); }
  .dock .d3 { background:linear-gradient(180deg, #FFF3D9, #FFD93F 55%, #D89B12); }
  .dock .d4 { background:linear-gradient(180deg, #E9F3FF, #8FB8FF 55%, #3D5AFE); }
  .dock .d5 { background:linear-gradient(180deg, #FFE9F3, #F5A8CB 55%, #C23A7B); }
  .dock .d6 { background:linear-gradient(180deg, #F0EBFF, #C9A9F5 55%, #7A3EC8); }
  .dock .sep { width:1px; height:40px; background:rgba(27,111,212,0.25); }
  .desk-icons { position:absolute; left:30px; top:100px; display:flex; flex-direction:column; gap:26px; }
  .desk-icons .di { display:flex; flex-direction:column; align-items:center; gap:7px; width:92px; }
  .desk-icons .di .ic { width:48px; height:48px; display:flex; align-items:center; justify-content:center; }
  .desk-icons .di span { font-size:12px; font-weight:800; color:#1B4F7A;
    text-shadow:0 1px 0 #FFF, 0 0 8px rgba(255,255,255,0.8); }
  svg.pix { width:42px; height:42px; }
  .caption {
    position:absolute; bottom:28px; right:18px; font-size:12px; font-weight:800; border-radius:14px;
    color:#1B6FD4; letter-spacing:0.4px; padding:6px 14px;
    background:linear-gradient(180deg, rgba(255,255,255,0.92), rgba(215,238,250,0.85));
    border:1px solid rgba(255,255,255,0.9); box-shadow:0 4px 12px rgba(62,155,214,0.25);
  }
"""

raero_body = f"""
  <div class="topbar">
    <div class="logo-box"><img src="file:///downloads/themes/logo-white.png"></div>
    <div class="app">ElTo OS</div>
    <div class="menu">Applications</div>
    <div class="menu">Places</div>
    <div class="menu">System</div>
    <div class="spacer"></div>
    <div class="clock">Mon Nov 23 &nbsp; 11:45 PM</div>
    <div class="tray"><span class="a"></span><span class="b"></span><span class="c"></span></div>
  </div>

  <div class="desk-icons">
{desk_icons_html('#3EA9F5', '#EAF6FD', '#C9D4DD', '#1B4F7A', 'rx="4"')}
  </div>

  <div class="win term">
    <div class="titlebar">Konsole &mdash; fastfetch<div class="tb-spacer"></div><div class="tbtn b1">_</div><div class="tbtn b2">&#9634;</div><div class="tbtn b3">&#10005;</div></div>
    <div class="screen">
{FASTFETCH.format(theme='Retro Aero')}
    </div>
  </div>

  <div class="win files">
    <div class="titlebar">Dolphin &mdash; Home<div class="tb-spacer"></div><div class="tbtn b1">_</div><div class="tbtn b2">&#9634;</div><div class="tbtn b3">&#10005;</div></div>
    <div class="body">
{tiles_html()}
    </div>
  </div>

  <div class="dock">
    <div class="ic logo"><img src="file:///downloads/themes/logo-white.png"></div>
    <div class="sep"></div>
    <div class="ic d1"><svg class="icn" viewBox="0 0 24 24">{DOCK_ICONS[0]}</svg></div>
    <div class="ic d2"><svg class="icn" viewBox="0 0 24 24">{DOCK_ICONS[1]}</svg></div>
    <div class="ic d3"><svg class="icn" viewBox="0 0 24 24">{DOCK_ICONS[2]}</svg></div>
    <div class="ic d4"><svg class="icn" viewBox="0 0 24 24">{DOCK_ICONS[3]}</svg></div>
    <div class="ic d5"><svg class="icn" viewBox="0 0 24 24">{DOCK_ICONS[4]}</svg></div>
    <div class="ic d6"><svg class="icn" viewBox="0 0 24 24">{DOCK_ICONS[5]}</svg></div>
  </div>
  <div class="caption">ElTo OS &middot; Retro Aero &middot; concept art, not a running system</div>
"""

themes = [
    ("mono", "file:///downloads/mono-wallpaper.png", mono_css, mono_body),
    ("aero", "file:///downloads/aero-wallpaper.png", aero_css, aero_body),
    ("y2k", "file:///downloads/y2k-wallpaper.png", y2k_css, y2k_body),
    ("95", "file:///downloads/95-wallpaper-teal.png", n95_css, n95_body),
    ("retroaero", "file:///downloads/retroaero-wallpaper.png", raero_css, raero_body),
]

for name, wp, css, body in themes:
    html = SKELETON.format(wallpaper=wp, css=css, body=body)
    with open(os.path.join(OUT, f"{name}-desktop.html"), "w") as f:
        f.write(html)
    print("wrote", name)
