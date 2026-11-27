// Authentic GRID OS Shelf Layout for KDE Plasma 6 (Light Variant — Resizable & Ultrawide-Friendly)
var panel = new Panel;
panel.location = "bottom";
panel.height = 48;
panel.floating = true;
panel.alignment = "center";
panel.hiding = "none";

var geo = screenGeometry(panel.screen);
var targetWidth = Math.min(geo.width, Math.max(1120, Math.round(geo.height * 1.38)));
panel.lengthMode = "custom";
panel.minimumLength = Math.min(targetWidth, 640);
panel.maximumLength = targetWidth;

// 1. Left: GRID OS Everything Button + GRID OS Desks Pill
var launcher = panel.addWidget("org.gridos.launcher");
if (!launcher) {
    launcher = panel.addWidget("org.kde.plasma.kickoff");
    if (launcher) {
        launcher.currentConfigGroup = ["General"];
        launcher.writeConfig("icon", "start-here-gridos");
    }
}
panel.addWidget("org.gridos.desks");

panel.addWidget("org.kde.plasma.panelspacer");

// 2. Center: GRID OS Pinned Icons-Only Shelf
var tasks = panel.addWidget("org.kde.plasma.icontasks");
if (tasks) {
    tasks.currentConfigGroup = ["General"];
    tasks.writeConfig("launchers", [
        "preferred://browser",
        "applications:org.kde.dolphin.desktop",
        "applications:org.kde.konsole.desktop",
        "applications:org.kde.kate.desktop",
        "applications:org.kde.discover.desktop",
        "applications:systemsettings.desktop"
    ]);
    tasks.writeConfig("indicateAudioStreams", true);
    tasks.writeConfig("fill", false);
    tasks.writeConfig("iconSpacing", 2);
}

panel.addWidget("org.kde.plasma.panelspacer");

// 3. Right: System Tray (with duplicates moved to ^ drawer) + Unified GRID OS Quick Settings Pill
var systray = panel.addWidget("org.kde.plasma.systemtray");
if (systray) {
    systray.currentConfigGroup = ["General"];
    systray.writeConfig("hiddenItems", [
        "org.kde.plasma.volume",
        "org.kde.plasma.networkmanagement",
        "org.kde.plasma.bluetooth",
        "org.kde.plasma.brightness",
        "org.kde.plasma.notifications",
        "org.kde.plasma.clipboard",
        "org.kde.plasma.mediacontroller"
    ]);
}

panel.addWidget("org.gridos.tote");

var quickSettings = panel.addWidget("org.gridos.quicksettings");
if (!quickSettings) {
    var clock = panel.addWidget("org.kde.plasma.digitalclock");
    if (clock) {
        clock.currentConfigGroup = ["Appearance"];
        clock.writeConfig("showDate", true);
        clock.writeConfig("dateDisplayFormat", "BesideTime");
        clock.writeConfig("dateFormat", "custom");
        clock.writeConfig("customDateFormat", "d MMM");
        clock.writeConfig("use24hFormat", 2);
        clock.writeConfig("autoFontAndSize", false);
        clock.writeConfig("fontFamily", "Noto Sans");
        clock.writeConfig("fontSize", 10);
        clock.writeConfig("fontWeight", 500);
    }
}

// 4. Far Right: Peek at Desktop / Show Desktop button
panel.addWidget("org.kde.plasma.showdesktop");

var desktopsArray = desktopsForActivity(currentActivity());
for (var j = 0; j < desktopsArray.length; j++) {
    desktopsArray[j].wallpaperPlugin = "org.kde.image";
}
