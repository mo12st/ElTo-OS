#!/usr/bin/env python3
"""Per-theme identity boards for ElTo OS multi-theme packs."""
import os

OUT = "/downloads/themes"

THEMES = {
    "retro95": {
        "title": "Retro 95",
        "tag": "Playful 90s reboot - bold outlines, pastel pop",
        "wall": "file:///downloads/retro95-wallpaper-memphis.png",
        "logo": "file:///downloads/themes/logo-dark.png",
        "logo_chip": "#F5E9DA",
        "palette": [("Cream", "#F5E9DA"), ("Teal Pop", "#2FA8A0"), ("Bubblegum", "#FF6FA5"),
                     ("Sunbeam", "#FFC93F"), ("Ink", "#2B2B2B"), ("Grape", "#7C5CBF")],
        "chrome_bg": "#F5E9DA", "chrome_fg": "#2B2B2B", "chrome_accent": "#FF6FA5",
        "icon_color": "#2FA8A0", "board_bg": "#FFF7EC", "board_fg": "#2B2B2B",
        "style": "Chunky rounded windows, 3px ink outlines, hard offset shadows, Memphis confetti",
    },
    "95": {
        "title": "95 (classic)",
        "tag": "Faithful mid-90s desktop - grey bevels on teal",
        "wall": "file:///downloads/95-wallpaper-teal.png",
        "logo": "file:///downloads/themes/logo-mint.png",
        "logo_chip": "#000080",
        "palette": [("Desktop Teal", "#008282"), ("Button Grey", "#C6C6C6"), ("Title Navy", "#000080"),
                     ("Highlight Blue", "#1084D0"), ("Dialog White", "#FFFFFF"), ("Folder Yellow", "#FFD866")],
        "chrome_bg": "#C6C6C6", "chrome_fg": "#000000", "chrome_accent": "#000080",
        "icon_color": "#000080", "board_bg": "#E8E8E8", "board_fg": "#000000",
        "style": "2px bevels (white/#555), navy gradient title bars, 16-color icons, taskbars",
    },
    "aero": {
        "title": "Aero",
        "tag": "Modern glass - frosted panels over soft aurora",
        "wall": "file:///downloads/aero-wallpaper.png",
        "logo": "file:///downloads/themes/logo-mint.png",
        "logo_chip": "#12395B",
        "palette": [("Sky", "#7EC8F0"), ("Glass Blue", "#3E9BDA"), ("Frost", "#EAF6FD"),
                     ("Deep Water", "#12395B"), ("ElTo Mint", "#73DCC0"), ("Soft Turquoise", "#42BDAF")],
        "chrome_bg": "rgba(255,255,255,0.55)", "chrome_fg": "#12395B", "chrome_accent": "#3E9BDA",
        "icon_color": "#1B6FD4", "board_bg": "#F2FAFE", "board_fg": "#12395B",
        "style": "Frosted blur panels, thin glass borders, soft shadows, rounded 14px corners",
    },
    "retroaero": {
        "title": "Retro Aero",
        "tag": "Glossy candy - jelly buttons, pinstripes, aqua shine",
        "wall": "file:///downloads/retroaero-wallpaper.png",
        "logo": "file:///downloads/themes/logo-white.png",
        "logo_chip": "#1B6FD4",
        "palette": [("Aqua Gloss", "#3EA9F5"), ("Candy Blue", "#1B6FD4"), ("Foam", "#D8F1FD"),
                     ("Jelly Green", "#7ED957"), ("Bubble Pink", "#F06EA8"), ("Lemon", "#FFC93F")],
        "chrome_bg": "linear-gradient(180deg, #8FDAF8, #1B6FD4)", "chrome_fg": "#FFFFFF",
        "chrome_accent": "#7ED957", "icon_color": "#1B6FD4", "board_bg": "#F0FAFF", "board_fg": "#1B4F7A",
        "style": "Glossy gradient title bars, candy round buttons, jelly tiles, pill dock",
    },
    "y2k": {
        "title": "Y2K",
        "tag": "Chrome millennium - liquid metal, violet glow",
        "wall": "file:///downloads/y2k-wallpaper.png",
        "logo": "file:///downloads/themes/logo-white.png",
        "logo_chip": "#1A1B26",
        "palette": [("Deep Space", "#1A1B26"), ("Lilac", "#B7A6F5"), ("Violet", "#8F7BD8"),
                     ("Chrome", "#C9D4DD"), ("Ice", "#EAF6FD"), ("Orchid", "#C9A9F5")],
        "chrome_bg": "rgba(26,27,38,0.72)", "chrome_fg": "#EAF6FD", "chrome_accent": "#B7A6F5",
        "icon_color": "#B7A6F5", "board_bg": "#14151F", "board_fg": "#EAF6FD",
        "style": "Dark frosted glass, violet accents, chrome spheres, pill dock, glow edges",
    },
    "mono": {
        "title": "Mono",
        "tag": "Black and white only - pure contrast minimal",
        "wall": "file:///downloads/mono-wallpaper.png",
        "logo": "file:///downloads/themes/logo-white.png",
        "logo_chip": "#111111",
        "palette": [("Black", "#000000"), ("Ink", "#111111"), ("Smoke", "#7A7A7A"),
                     ("Paper", "#FAFAFA"), ("White", "#FFFFFF")],
        "chrome_bg": "#FAFAFA", "chrome_fg": "#111111", "chrome_accent": "#111111",
        "icon_color": "#111111", "board_bg": "#FFFFFF", "board_fg": "#111111",
        "style": "Flat 1px hairlines, no color anywhere, square geometry, line icons",
    },
}

BOARD = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
  * {{ margin:0; padding:0; box-sizing:border-box; font-family:'Noto Sans','DejaVu Sans',sans-serif; }}
  body {{ width:1920px; height:1080px; background:{board_bg}; color:{board_fg}; padding:64px 80px; }}
  .head {{ display:flex; align-items:center; gap:28px; }}
  .logo-chip {{ width:96px; height:96px; border-radius:22px; background:{logo_chip};
    display:flex; align-items:center; justify-content:center; box-shadow:0 8px 24px rgba(0,0,0,0.15); }}
  .logo-chip img {{ width:72px; height:72px; }}
  h1 {{ font-size:54px; font-weight:800; letter-spacing:-0.5px; }}
  .tag {{ font-size:20px; opacity:0.75; margin-top:6px; }}
  .cols {{ display:flex; gap:64px; margin-top:52px; }}
  .col {{ flex:1; }}
  h2 {{ font-size:15px; font-weight:800; letter-spacing:2.5px; text-transform:uppercase; opacity:0.6; margin-bottom:18px; }}
  .swatches {{ display:flex; flex-direction:column; gap:12px; }}
  .sw {{ display:flex; align-items:center; gap:16px; }}
  .sw .chip {{ width:64px; height:44px; border-radius:10px; border:1px solid rgba(0,0,0,0.15); }}
  .sw .name {{ font-size:17px; font-weight:700; width:150px; }}
  .sw .hex {{ font-size:15px; font-family:'DejaVu Sans Mono',monospace; opacity:0.7; }}
  .type-main {{ font-size:44px; font-weight:800; }}
  .type-sub {{ font-size:20px; margin-top:8px; opacity:0.8; }}
  .type-ar {{ font-size:30px; margin-top:14px; font-weight:600; }}
  .type-meta {{ font-size:14px; margin-top:14px; font-family:'DejaVu Sans Mono',monospace; opacity:0.6; }}
  .icons {{ display:flex; gap:22px; }}
  .icon-cell {{ width:76px; height:76px; border-radius:16px; border:1.5px solid {icon_color};
    display:flex; align-items:center; justify-content:center; }}
  .icon-cell svg {{ width:38px; height:38px; stroke:{icon_color}; fill:none; stroke-width:1.8;
    stroke-linecap:round; stroke-linejoin:round; }}
  .chrome {{ border-radius:14px; overflow:hidden; border:1px solid rgba(0,0,0,0.18);
    box-shadow:0 14px 34px rgba(0,0,0,0.18); }}
  .chrome .tb {{ height:44px; background:{chrome_bg}; display:flex; align-items:center;
    padding:0 16px; gap:8px; color:{chrome_fg}; font-size:14px; font-weight:700; }}
  .chrome .dots {{ margin-left:auto; display:flex; gap:7px; }}
  .chrome .dots span {{ width:13px; height:13px; border-radius:50%; background:{chrome_accent}; opacity:0.85; }}
  .chrome .body {{ height:120px; background:rgba(255,255,255,0.5);
    background-image:linear-gradient(rgba(128,128,128,0.14) 1px, transparent 1px); background-size:100% 30px; }}
  .wall-thumb {{ margin-top:26px; width:100%; height:200px; border-radius:16px;
    background-image:url('{wall}'); background-size:cover; background-position:center;
    border:1px solid rgba(0,0,0,0.15); }}
  .style-note {{ margin-top:20px; font-size:15.5px; line-height:1.55; opacity:0.8; max-width:520px; }}
  .foot {{ position:absolute; bottom:34px; left:80px; right:80px; display:flex;
    justify-content:space-between; font-size:13px; opacity:0.55; }}
</style></head>
<body>
  <div class="head">
    <div class="logo-chip"><img src="{logo}"></div>
    <div><h1>ElTo OS &middot; {title}</h1><div class="tag">{tag}</div></div>
  </div>
  <div class="cols">
    <div class="col">
      <h2>Palette</h2>
      <div class="swatches">
{swatches}
      </div>
    </div>
    <div class="col">
      <h2>Typography</h2>
      <div class="type-main">ElTo OS</div>
      <div class="type-sub">The quick brown fox jumps over the lazy dog 0123456789</div>
      <div class="type-ar">&#1606;&#1592;&#1575;&#1605; &#1573;&#1604;&#1578;&#1608; &mdash; &#1581;&#1575;&#1587;&#1608;&#1576;&#1603;&#1548; &#1576;&#1591;&#1585;&#1610;&#1602;&#1578;&#1603;</div>
      <div class="type-meta">Noto Sans &middot; Noto Sans Arabic &middot; DejaVu Sans Mono (terminal)</div>
      <h2 style="margin-top:34px;">Icon family</h2>
      <div class="icons">
{icons}
      </div>
      <div class="style-note">{style}</div>
    </div>
    <div class="col">
      <h2>Window chrome</h2>
      <div class="chrome">
        <div class="tb">Dolphin &mdash; Home<span class="dots"><span></span><span></span><span></span></span></div>
        <div class="body"></div>
      </div>
      <div class="wall-thumb"></div>
    </div>
  </div>
  <div class="foot"><span>ElTo OS identity system &middot; theme board</span><span>concept art, not a running system</span></div>
</body></html>"""

ICON_SVGS = [
    '<path d="M3 6h7l2 2h9v11H3z"/>',
    '<circle cx="11" cy="11" r="7"/><path d="M16 16l5 5"/>',
    '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18-3-3.5-3-14.5 0-18z"/>',
    '<rect x="3" y="4" width="18" height="14" rx="2"/><path d="M7 9l3 3-3 3M13 15h5"/>',
    '<rect x="4" y="4" width="16" height="16" rx="4"/><path d="M8 12h8M12 8v8"/>',
]

for key, t in THEMES.items():
    swatches = "\n".join(
        f'        <div class="sw"><div class="chip" style="background:{hexv}"></div>'
        f'<div class="name">{name}</div><div class="hex">{hexv}</div></div>'
        for name, hexv in t["palette"])
    icons = "\n".join(
        f'        <div class="icon-cell"><svg viewBox="0 0 24 24">{svg}</svg></div>'
        for svg in ICON_SVGS)
    html = BOARD.format(swatches=swatches, icons=icons, **t)
    with open(os.path.join(OUT, f"board-{key}.html"), "w") as f:
        f.write(html)
    print("wrote board", key)
