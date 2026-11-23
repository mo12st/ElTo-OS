#!/usr/bin/env python3
"""Boot splash + login concepts for the 6 new ElTo OS themes, as 3x2 grids."""
import os

OUT = "/downloads/themes"

THEMES = [
    ("Retro 95", "file:///downloads/retro95-wallpaper-memphis.png", "file:///downloads/themes/logo-dark.png",
     "#F5E9DA", "#2B2B2B", "#2FA8A0", "6px"),
    ("95 (classic)", "file:///downloads/95-wallpaper-teal.png", "file:///downloads/themes/logo-mint.png",
     "#008282", "#FFFFFF", "#C6C6C6", "0px"),
    ("Aero", "file:///downloads/aero-wallpaper.png", "file:///downloads/themes/logo-white.png",
     "#12395B", "#FFFFFF", "#73DCC0", "18px"),
    ("Retro Aero", "file:///downloads/retroaero-wallpaper.png", "file:///downloads/themes/logo-white.png",
     "#1B6FD4", "#FFFFFF", "#7ED3F7", "22px"),
    ("Y2K", "file:///downloads/y2k-wallpaper.png", "file:///downloads/themes/logo-white.png",
     "#1A1B26", "#EAF6FD", "#B7A6F5", "16px"),
    ("Mono", "file:///downloads/mono-wallpaper.png", "file:///downloads/themes/logo-white.png",
     "#000000", "#FFFFFF", "#FFFFFF", "0px"),
]

BOOT = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
  * {{ margin:0; padding:0; box-sizing:border-box; font-family:'Noto Sans','DejaVu Sans',sans-serif; }}
  body {{ width:1920px; height:1080px; background:#111; display:grid;
    grid-template-columns:repeat(3,1fr); grid-template-rows:repeat(2,1fr); gap:6px; padding:6px; }}
  .cell {{ position:relative; overflow:hidden; border-radius:4px;
    background-size:cover; background-position:center; display:flex;
    flex-direction:column; align-items:center; justify-content:center; gap:22px; }}
  .cell .shade {{ position:absolute; inset:0; background:rgba(0,0,0,0.18); }}
  .cell img {{ width:110px; height:110px; position:relative; filter:drop-shadow(0 6px 18px rgba(0,0,0,0.35)); }}
  .cell .brand {{ position:relative; font-size:30px; font-weight:800; letter-spacing:1px; }}
  .cell .dots {{ position:relative; display:flex; gap:10px; margin-top:6px; }}
  .cell .dots span {{ width:11px; height:11px; border-radius:50%; }}
  .cell .lbl {{ position:absolute; top:14px; left:16px; font-size:13.5px; font-weight:700;
    letter-spacing:1px; text-transform:uppercase; padding:4px 10px; border-radius:4px; background:rgba(0,0,0,0.35); color:#FFF; }}
</style></head><body>
{cells}
</body></html>"""

LOGIN = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
  * {{ margin:0; padding:0; box-sizing:border-box; font-family:'Noto Sans','DejaVu Sans',sans-serif; }}
  body {{ width:1920px; height:1080px; background:#111; display:grid;
    grid-template-columns:repeat(3,1fr); grid-template-rows:repeat(2,1fr); gap:6px; padding:6px; }}
  .cell {{ position:relative; overflow:hidden; border-radius:4px;
    background-size:cover; background-position:center; display:flex;
    flex-direction:column; align-items:center; justify-content:center; gap:16px; }}
  .cell .shade {{ position:absolute; inset:0; background:rgba(0,0,0,0.22); }}
  .card {{ position:relative; display:flex; flex-direction:column; align-items:center; gap:14px;
    padding:34px 46px; }}
  .avatar {{ width:84px; height:84px; border-radius:50%; display:flex; align-items:center; justify-content:center; }}
  .avatar img {{ width:58px; height:58px; }}
  .user {{ font-size:21px; font-weight:800; }}
  .field {{ width:240px; height:42px; display:flex; align-items:center; padding:0 16px; gap:8px;
    font-size:17px; letter-spacing:4px; }}
  .go {{ width:42px; height:42px; border-radius:50%; display:flex; align-items:center; justify-content:center;
    font-size:18px; font-weight:800; }}
  .cell .lbl {{ position:absolute; top:14px; left:16px; font-size:13.5px; font-weight:700;
    letter-spacing:1px; text-transform:uppercase; padding:4px 10px; border-radius:4px; background:rgba(0,0,0,0.35); color:#FFF; }}
</style></head><body>
{cells}
</body></html>"""

boot_cells, login_cells = [], []
for name, wall, logo, chip, fg, accent, radius in THEMES:
    boot_cells.append(f"""  <div class="cell" style="background-image:url('{wall}')">
    <div class="shade"></div>
    <div class="lbl">Boot &middot; {name}</div>
    <img src="{logo}">
    <div class="brand" style="color:{fg}">ElTo OS</div>
    <div class="dots"><span style="background:{accent}"></span><span style="background:{accent};opacity:0.6"></span><span style="background:{accent};opacity:0.3"></span></div>
  </div>""")
    login_cells.append(f"""  <div class="cell" style="background-image:url('{wall}')">
    <div class="shade"></div>
    <div class="lbl">Login &middot; {name}</div>
    <div class="card" style="background:{chip}; border-radius:{radius}; box-shadow:0 16px 40px rgba(0,0,0,0.35)">
      <div class="avatar" style="background:rgba(255,255,255,0.15)"><img src="{logo}"></div>
      <div class="user" style="color:{fg}">mostafa</div>
      <div class="field" style="background:rgba(255,255,255,0.92); border-radius:{radius}; color:#333">&#8226;&#8226;&#8226;&#8226;&#8226;&#8226;&#8226;&#8226;</div>
      <div class="go" style="background:{accent}; color:{chip}">&#10140;</div>
    </div>
  </div>""")

with open(os.path.join(OUT, "boot-grid.html"), "w") as f:
    f.write(BOOT.format(cells="\n".join(boot_cells)))
with open(os.path.join(OUT, "login-grid.html"), "w") as f:
    f.write(LOGIN.format(cells="\n".join(login_cells)))
print("wrote boot + login grids")
