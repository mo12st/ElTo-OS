// ElTo default panel: bottom bar, centered tasks, mint-on-charcoal identity.
// Runs once at first login for new users.
var panel = new Panel();
panel.location = "bottom";
panel.height = 44;
panel.hiding = "none";
panel.alignment = "center";
panel.lengthMode = "fill";

var launcher = panel.addWidget("org.kde.plasma.kickoff");
launcher.currentConfigGroup = ["General"];
launcher.writeConfig("icon", "elto");
launcher.writeConfig("systemFavorites", "suspend,hibernate,reboot,shutdown");

panel.addWidget("org.kde.plasma.pager");

var tasks = panel.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", [
    "applications:org.kde.dolphin.desktop",
    "applications:firefox.desktop",
    "applications:org.kde.konsole.desktop",
    "applications:org.kde.kate.desktop",
    "applications:org.elto.ControlCenter.desktop"
]);

panel.addWidget("org.kde.plasma.marginsseparator");

var tray = panel.addWidget("org.kde.plasma.systemtray");
panel.addWidget("org.kde.plasma.digitalclock");
panel.addWidget("org.kde.plasma.showdesktop");
