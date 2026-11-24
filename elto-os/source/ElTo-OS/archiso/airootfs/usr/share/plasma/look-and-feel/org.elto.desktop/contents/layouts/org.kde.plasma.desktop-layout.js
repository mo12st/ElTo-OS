// ElTo default panel: bottom bar, centered tasks, Classic mint identity.
// Runs once at first login for new users.
var panel = new Panel();
panel.location = "bottom";
panel.height = 52;
panel.hiding = "none";
panel.alignment = "center";
panel.lengthMode = "custom";
panel.length = Math.round(screenGeometry(0).width * 0.62);

// Workspace and status live on the separate top bar.

var tasks = panel.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", [
    "applications:org.kde.dolphin.desktop",
    "applications:firefox.desktop",
    "applications:org.kde.konsole.desktop",
    "applications:org.kde.kate.desktop",
    "applications:org.elto.ControlCenter.desktop"
]);

panel.floating = true;

var top = new Panel();
top.location = "top";
top.height = 38;
top.hiding = "none";
top.lengthMode = "fill";
top.floating = true;
var home = top.addWidget("org.kde.plasma.kickoff");
home.currentConfigGroup = ["General"];
home.writeConfig("icon", "elto");
top.addWidget("org.elto.classicbadge");
home.globalShortcut = "Alt+F1";
home.writeConfig("systemFavorites", "suspend,hibernate,reboot,shutdown");
var places = top.addWidget("org.kde.plasma.icon");
places.currentConfigGroup = ["General"];
places.writeConfig("url", "applications:org.kde.dolphin.desktop");
top.addWidget("org.kde.plasma.pager");
top.addWidget("org.kde.plasma.panelspacer");

var tray = top.addWidget("org.kde.plasma.systemtray");
top.addWidget("org.kde.plasma.digitalclock");
panel.addWidget("org.kde.plasma.showdesktop");

// Only initial desktops, never overwrite an existing user layout on apply.
var initialDesktops = desktops();
for (var i = 0; i < initialDesktops.length; i++) {
    initialDesktops[i].wallpaperPlugin = "org.kde.image";
    initialDesktops[i].currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    initialDesktops[i].writeConfig("Image", "file:///usr/share/wallpapers/ElToClassic/contents/images/1920x1080.png");
}
