import gi, os, sys, base64, threading
gi.require_version("Gio", "2.0")
from gi.repository import Gio, GLib
from PIL import Image
name = sys.argv[1]
r, w = os.pipe()
conn = Gio.bus_get_sync(Gio.BusType.SESSION, None)
fl = Gio.UnixFDList(); idx = fl.append(w)
data = []
def rd():
    while True:
        b = os.read(r, 1 << 20)
        if not b: break
        data.append(b)
th = threading.Thread(target=rd, daemon=True); th.start()
params = GLib.Variant("(a{sv}h)", ({"include-cursor": GLib.Variant("b", False), "native-resolution": GLib.Variant("b", True)}, idx))
res = conn.call_with_unix_fd_list_sync("org.kde.KWin", "/org/kde/KWin/ScreenShot2", "org.kde.KWin.ScreenShot2", "CaptureWorkspace", params, None, Gio.DBusCallFlags.NONE, 20000, fl, None)
os.close(w)
md = res[0].unpack()[0]
th.join(10)
raw = b"".join(data)
print("SHOTMETA", {k: md[k] for k in md if k in ("width", "height", "stride", "format", "type")}, "bytes", len(raw))
wd, ht, st = md["width"], md["height"], md["stride"]
im = Image.frombuffer("RGBA", (wd, ht), raw[: st * ht], "raw", "BGRA", st, 1)
im.save("/tmp/%s.png" % name)
print("===== BEGIN-SHOT %s =====" % name)
print(base64.b64encode(open("/tmp/%s.png" % name, "rb").read()).decode())
