import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import QtCore

import org.kde.plasma.plasmoid
import org.kde.plasma.plasma5support as Plasma5Support
import org.kde.kirigami as Kirigami

PlasmoidItem {
    id: root

    readonly property bool isDark: Kirigami.Theme.backgroundColor.hslLightness < 0.5
    readonly property color accentColor: Kirigami.Theme.highlightColor
    readonly property color accentTextColor: accentColor.hslLightness > 0.58 ? "#202124" : "#ffffff"
    readonly property color cardBg: isDark ? "#282a2e" : "#ffffff"
    readonly property color tileBg: isDark ? Qt.rgba(1, 1, 1, 0.07) : Qt.rgba(0, 0, 0, 0.045)
    readonly property color tileHover: isDark ? Qt.rgba(1, 1, 1, 0.13) : Qt.rgba(0, 0, 0, 0.085)
    readonly property color hairline: isDark ? Qt.rgba(1, 1, 1, 0.12) : Qt.rgba(0, 0, 0, 0.10)

    property string statusMsg: ""
    property bool scheduleEnabled: false
    property bool desksEnabled: true
    property bool toteDotEnabled: false
    property string widgetStyle: "kvantum"
    property string soundTheme: "GridOS-Material"
    property string homePath: StandardPaths.standardLocations(StandardPaths.HomeLocation)[0].toString().replace(/^file:\/\//, "")

    preferredRepresentation: fullRepresentation
    Plasmoid.title: "Wallpaper & Style"
    Plasmoid.icon: "preferences-desktop-theme-global"

    Timer {
        id: statusTimer
        interval: 2600
        onTriggered: root.statusMsg = ""
    }

    function flash(msg) {
        statusMsg = msg;
        statusTimer.restart();
    }

    Plasma5Support.DataSource {
        id: runner
        engine: "executable"
        connectedSources: []
        onNewData: function(sourceName, data) {
            var out = (data["stdout"] || "").trim();
            if (sourceName.indexOf("GRIDOS_HUB_STATUS") !== -1 && out.length > 0) {
                var lines = out.split("\n");
                for (var i = 0; i < lines.length; ++i) {
                    if (lines[i].indexOf("schedule=enabled") !== -1) root.scheduleEnabled = true;
                    if (lines[i].indexOf("schedule=disabled") !== -1) root.scheduleEnabled = false;
                    if (lines[i].indexOf("style=") === 0) root.widgetStyle = lines[i].substring(6).trim();
                    if (lines[i].indexOf("sound=") === 0) root.soundTheme = lines[i].substring(6).trim();
                    if (lines[i].indexOf("desks=true") === 0) root.desksEnabled = true;
                    if (lines[i].indexOf("desks=false") === 0) root.desksEnabled = false;
                    if (lines[i].indexOf("tote_dot=true") === 0) root.toteDotEnabled = true;
                    if (lines[i].indexOf("tote_dot=false") === 0) root.toteDotEnabled = false;
                }
            }
            disconnectSource(sourceName);
        }
        function exec(cmd) { connectSource(cmd); }
    }

    function refreshStatus() {
        runner.exec("sh -c 'GRIDOS_HUB_STATUS=1; $HOME/.local/bin/gridos-theme-switch --status; echo style=$(kreadconfig6 --file kdeglobals --group KDE --key widgetStyle); echo sound=$(kreadconfig6 --file kdeglobals --group Sounds --key Theme); $HOME/.local/bin/gridos-shelf-toggle status 2>/dev/null || true'");
    }

    Component.onCompleted: refreshStatus()

    fullRepresentation: Rectangle {
        Layout.preferredWidth: 740
        Layout.preferredHeight: 620
        Layout.minimumWidth: 620
        Layout.minimumHeight: 540
        color: isDark ? "#202124" : "#f1f3f4"

        Flickable {
            anchors.fill: parent
            anchors.margins: 24
            contentHeight: hubCol.implicitHeight
            clip: true

            ColumnLayout {
                id: hubCol
                width: parent.width
                spacing: 18

                // Header
                RowLayout {
                    Layout.fillWidth: true
                    spacing: 12

                    Kirigami.Icon {
                        source: "preferences-desktop-theme-global"
                        Layout.preferredWidth: 36
                        Layout.preferredHeight: 36
                    }
                    ColumnLayout {
                        Layout.fillWidth: true
                        spacing: 2
                        Text {
                            text: "Wallpaper & Style"
                            font.pixelSize: 22
                            font.weight: Font.DemiBold
                            color: Kirigami.Theme.textColor
                        }
                        Text {
                            text: "GRID OS Material You Personalization Hub for KDE Plasma 6"
                            font.pixelSize: 12
                            color: Kirigami.Theme.disabledTextColor
                        }
                    }

                    Rectangle {
                        visible: root.statusMsg.length > 0
                        height: 30
                        width: flashTxt.implicitWidth + 24
                        radius: 15
                        color: Qt.rgba(root.accentColor.r, root.accentColor.g, root.accentColor.b, root.isDark ? 0.24 : 0.16)
                        Text {
                            id: flashTxt
                            anchors.centerIn: parent
                            text: root.statusMsg
                            font.pixelSize: 12
                            font.weight: Font.DemiBold
                            color: root.accentColor
                        }
                    }
                }

                // CARD 1: Appearance Mode + Material You Accents
                Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: appearCol.implicitHeight + 32
                    radius: 22
                    color: root.cardBg
                    border.width: 1
                    border.color: root.hairline

                    ColumnLayout {
                        id: appearCol
                        anchors.left: parent.left
                        anchors.right: parent.right
                        anchors.top: parent.top
                        anchors.margins: 16
                        spacing: 14

                        Text {
                            text: "Theme & Material You Colors"
                            font.pixelSize: 14
                            font.weight: Font.DemiBold
                            color: Kirigami.Theme.textColor
                        }

                        // Light / Dark Mode Big Material Pills
                        RowLayout {
                            Layout.fillWidth: true
                            spacing: 12

                            component ModeCard: Rectangle {
                                id: mcard
                                property string title: ""
                                property string sub: ""
                                property string iconName: ""
                                property bool selected: false
                                signal clicked()

                                Layout.fillWidth: true
                                Layout.preferredHeight: 62
                                radius: 18
                                color: mcard.selected
                                       ? Qt.rgba(root.accentColor.r, root.accentColor.g, root.accentColor.b, root.isDark ? 0.24 : 0.15)
                                       : (mcMa.containsMouse ? root.tileHover : root.tileBg)
                                border.width: mcard.selected ? 2 : 1
                                border.color: mcard.selected ? root.accentColor : root.hairline

                                RowLayout {
                                    anchors.fill: parent
                                    anchors.leftMargin: 16
                                    anchors.rightMargin: 16
                                    spacing: 12
                                    Kirigami.Icon {
                                        source: mcard.iconName
                                        Layout.preferredWidth: 22
                                        Layout.preferredHeight: 22
                                        isMask: true
                                        color: mcard.selected ? root.accentColor : Kirigami.Theme.textColor
                                    }
                                    ColumnLayout {
                                        Layout.fillWidth: true
                                        spacing: 1
                                        Text {
                                            text: mcard.title
                                            font.pixelSize: 13
                                            font.weight: Font.DemiBold
                                            color: Kirigami.Theme.textColor
                                        }
                                        Text {
                                            text: mcard.sub
                                            font.pixelSize: 11
                                            color: Kirigami.Theme.disabledTextColor
                                        }
                                    }
                                }
                                MouseArea {
                                    id: mcMa
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: mcard.clicked()
                                }
                            }

                            ModeCard {
                                title: "GRID OS Light"
                                sub: "Clean paper white & Grid Blue"
                                iconName: "weather-clear"
                                selected: !root.isDark
                                onClicked: {
                                    runner.exec("$HOME/.local/bin/gridos-theme-switch --light");
                                    root.flash("Switched to Material Light");
                                }
                            }
                            ModeCard {
                                title: "GRID OS Dark"
                                sub: "Soft charcoal #202124 & pastel tones"
                                iconName: "weather-clear-night"
                                selected: root.isDark
                                onClicked: {
                                    runner.exec("$HOME/.local/bin/gridos-theme-switch --dark");
                                    root.flash("Switched to Material Dark");
                                }
                            }
                        }

                        // 5 Material You Accents + Auto from Wallpaper
                        RowLayout {
                            Layout.fillWidth: true
                            spacing: 10

                            Repeater {
                                model: [
                                    { slug: "auto",     label: "Auto",        swatch: "" },
                                    { slug: "blue",     label: "Grid Blue", swatch: root.isDark ? "#8ab4f8" : "#1a73e8" },
                                    { slug: "sage",     label: "Sage",        swatch: root.isDark ? "#81c995" : "#1e8e3e" },
                                    { slug: "lavender", label: "Lavender",    swatch: root.isDark ? "#c58af9" : "#7b4ce2" },
                                    { slug: "coral",    label: "Coral",       swatch: root.isDark ? "#f28b82" : "#d93025" },
                                    { slug: "amber",    label: "Amber",       swatch: root.isDark ? "#fdd663" : "#c26401" }
                                ]

                                delegate: Rectangle {
                                    Layout.fillWidth: true
                                    Layout.preferredHeight: 42
                                    radius: 21
                                    color: acMa.containsMouse ? root.tileHover : root.tileBg
                                    border.width: 1
                                    border.color: root.hairline

                                    RowLayout {
                                        anchors.centerIn: parent
                                        spacing: 7
                                        Rectangle {
                                            visible: modelData.swatch.length > 0
                                            width: 16; height: 16; radius: 8
                                            color: modelData.swatch || "transparent"
                                        }
                                        Text {
                                            text: modelData.label
                                            font.pixelSize: 12
                                            font.weight: Font.Medium
                                            color: modelData.slug === "auto" ? root.accentColor : Kirigami.Theme.textColor
                                        }
                                    }
                                    MouseArea {
                                        id: acMa
                                        anchors.fill: parent
                                        hoverEnabled: true
                                        cursorShape: Qt.PointingHandCursor
                                        onClicked: {
                                            runner.exec("$HOME/.local/bin/gridos-theme-switch --accent " + modelData.slug);
                                            root.flash("Applied " + modelData.label + " accent");
                                        }
                                    }
                                }
                            }
                        }
                    }
                }

                // CARD 2: 4K GRID OS Material You Wallpapers
                Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: wallCol.implicitHeight + 32
                    radius: 22
                    color: root.cardBg
                    border.width: 1
                    border.color: root.hairline

                    ColumnLayout {
                        id: wallCol
                        anchors.left: parent.left
                        anchors.right: parent.right
                        anchors.top: parent.top
                        anchors.margins: 16
                        spacing: 12

                        RowLayout {
                            Layout.fillWidth: true
                            Text {
                                text: "4K GRID OS Wallpapers"
                                font.pixelSize: 14
                                font.weight: Font.DemiBold
                                color: Kirigami.Theme.textColor
                                Layout.fillWidth: true
                            }
                            Rectangle {
                                height: 30
                                width: moreWallTxt.implicitWidth + 24
                                radius: 15
                                color: mwMa.containsMouse ? root.tileHover : root.tileBg
                                Text {
                                    id: moreWallTxt
                                    anchors.centerIn: parent
                                    text: "All KDE Wallpapers…"
                                    font.pixelSize: 11
                                    font.weight: Font.Medium
                                    color: root.accentColor
                                }
                                MouseArea {
                                    id: mwMa
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: runner.exec("kcmshell6 kcm_wallpaper")
                                }
                            }
                        }

                        RowLayout {
                            Layout.fillWidth: true
                            spacing: 12

                            Repeater {
                                model: [
                                    { title: "GRID OS Material Night (4K)", path: root.homePath + "/.local/share/wallpapers/GridOS-Material-Night/contents/images/3840x2160.png" },
                                    { title: "GRID OS Material Day (4K)",   path: root.homePath + "/.local/share/wallpapers/GridOS-Material-Day/contents/images/3840x2160.png" }
                                ]
                                delegate: Rectangle {
                                    Layout.fillWidth: true
                                    Layout.preferredHeight: 118
                                    radius: 16
                                    color: root.tileBg
                                    border.width: wMa.containsMouse ? 2 : 1
                                    border.color: wMa.containsMouse ? root.accentColor : root.hairline
                                    clip: true

                                    Image {
                                        anchors.fill: parent
                                        source: "file://" + modelData.path
                                        fillMode: Image.PreserveAspectCrop
                                        asynchronous: true
                                        sourceSize.width: 480
                                        sourceSize.height: 270
                                    }

                                    Rectangle {
                                        anchors.left: parent.left
                                        anchors.right: parent.right
                                        anchors.bottom: parent.bottom
                                        height: 30
                                        color: Qt.rgba(0, 0, 0, 0.58)
                                        Text {
                                            anchors.centerIn: parent
                                            text: modelData.title
                                            font.pixelSize: 12
                                            font.weight: Font.Medium
                                            color: "#ffffff"
                                        }
                                    }

                                    MouseArea {
                                        id: wMa
                                        anchors.fill: parent
                                        hoverEnabled: true
                                        cursorShape: Qt.PointingHandCursor
                                        onClicked: {
                                            var p = modelData.path;
                                            runner.exec("sh -c 'plasma-apply-wallpaperimage \"" + p + "\" && kwriteconfig6 --file kscreenlockerrc --group Greeter --group Wallpaper --group org.kde.image --group General --key Image \"file://" + p + "\"'");
                                            root.flash("Applied " + modelData.title);
                                        }
                                    }
                                }
                            }
                        }
                    }
                }

                // CARD 3: System Controls (Day/Night Schedule, Qt Widget Style, GRID OS Sound Theme)
                Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: sysCol.implicitHeight + 32
                    radius: 22
                    color: root.cardBg
                    border.width: 1
                    border.color: root.hairline

                    ColumnLayout {
                        id: sysCol
                        anchors.left: parent.left
                        anchors.right: parent.right
                        anchors.top: parent.top
                        anchors.margins: 16
                        spacing: 12

                        Text {
                            text: "Schedule, Widgets & Sound"
                            font.pixelSize: 14
                            font.weight: Font.DemiBold
                            color: Kirigami.Theme.textColor
                        }

                        // Row 1: Automatic Day/Night Schedule
                        RowLayout {
                            Layout.fillWidth: true
                            ColumnLayout {
                                Layout.fillWidth: true
                                spacing: 1
                                Text {
                                    text: "Automatic Day/Night Schedule (07:30 Light / 19:30 Dark)"
                                    font.pixelSize: 13
                                    font.weight: Font.Medium
                                    color: Kirigami.Theme.textColor
                                }
                                Text {
                                    text: root.scheduleEnabled ? "Active via systemd user timers" : "Disabled — manual toggle only"
                                    font.pixelSize: 11
                                    color: Kirigami.Theme.disabledTextColor
                                }
                            }
                            Rectangle {
                                width: 92; height: 34; radius: 17
                                color: root.scheduleEnabled ? root.accentColor : (scMa.containsMouse ? root.tileHover : root.tileBg)
                                Text {
                                    anchors.centerIn: parent
                                    text: root.scheduleEnabled ? "Enabled" : "Enable"
                                    font.pixelSize: 12
                                    font.weight: Font.DemiBold
                                    color: root.scheduleEnabled ? root.accentTextColor : Kirigami.Theme.textColor
                                }
                                MouseArea {
                                    id: scMa
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: {
                                        if (root.scheduleEnabled) {
                                            runner.exec("$HOME/.local/bin/gridos-theme-switch --disable-schedule");
                                            root.scheduleEnabled = false;
                                            root.flash("Disabled Day/Night schedule");
                                        } else {
                                            runner.exec("$HOME/.local/bin/gridos-theme-switch --enable-schedule --day 07:30 --night 19:30");
                                            root.scheduleEnabled = true;
                                            root.flash("Enabled 07:30 / 19:30 schedule");
                                        }
                                    }
                                }
                            }
                        }

                        Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 1; color: root.hairline }

                        // Row 2: Qt Widget Style (Kvantum vs Breeze)
                        RowLayout {
                            Layout.fillWidth: true
                            ColumnLayout {
                                Layout.fillWidth: true
                                spacing: 1
                                Text {
                                    text: "Qt Application Widget Style"
                                    font.pixelSize: 13
                                    font.weight: Font.Medium
                                    color: Kirigami.Theme.textColor
                                }
                                Text {
                                    text: "Kvantum Material You (rounded pills) or KDE Breeze"
                                    font.pixelSize: 11
                                    color: Kirigami.Theme.disabledTextColor
                                }
                            }
                            RowLayout {
                                spacing: 6
                                Repeater {
                                    model: [
                                        { id: "kvantum", label: "Kvantum" },
                                        { id: "Breeze",  label: "Breeze" }
                                    ]
                                    delegate: Rectangle {
                                        readonly property bool active: root.widgetStyle.toLowerCase() === modelData.id.toLowerCase()
                                        width: 84; height: 32; radius: 16
                                        color: active ? root.accentColor : (wsMa.containsMouse ? root.tileHover : root.tileBg)
                                        Text {
                                            anchors.centerIn: parent
                                            text: modelData.label
                                            font.pixelSize: 12
                                            font.weight: Font.DemiBold
                                            color: active ? root.accentTextColor : Kirigami.Theme.textColor
                                        }
                                        MouseArea {
                                            id: wsMa
                                            anchors.fill: parent
                                            hoverEnabled: true
                                            cursorShape: Qt.PointingHandCursor
                                            onClicked: {
                                                root.widgetStyle = modelData.id;
                                                runner.exec("kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle " + modelData.id);
                                                root.flash("Widget style: " + modelData.label + " (reopen apps)");
                                            }
                                        }
                                    }
                                }
                            }
                        }

                        Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 1; color: root.hairline }

                        // Row 3: GRID OS Material Sound Theme
                        RowLayout {
                            Layout.fillWidth: true
                            ColumnLayout {
                                Layout.fillWidth: true
                                spacing: 1
                                Text {
                                    text: "System Sound Theme"
                                    font.pixelSize: 13
                                    font.weight: Font.Medium
                                    color: Kirigami.Theme.textColor
                                }
                                Text {
                                    text: "Soft GRID OS Material acoustic chimes vs KDE Ocean"
                                    font.pixelSize: 11
                                    color: Kirigami.Theme.disabledTextColor
                                }
                            }
                            RowLayout {
                                spacing: 6
                                Repeater {
                                    model: [
                                        { id: "GridOS-Material", label: "GRID OS" },
                                        { id: "ocean",             label: "Ocean" }
                                    ]
                                    delegate: Rectangle {
                                        readonly property bool active: root.soundTheme === modelData.id
                                        width: 90; height: 32; radius: 16
                                        color: active ? root.accentColor : (snMa.containsMouse ? root.tileHover : root.tileBg)
                                        Text {
                                            anchors.centerIn: parent
                                            text: modelData.label
                                            font.pixelSize: 12
                                            font.weight: Font.DemiBold
                                            color: active ? root.accentTextColor : Kirigami.Theme.textColor
                                        }
                                        MouseArea {
                                            id: snMa
                                            anchors.fill: parent
                                            hoverEnabled: true
                                            cursorShape: Qt.PointingHandCursor
                                            onClicked: {
                                                root.soundTheme = modelData.id;
                                                runner.exec("sh -c 'kwriteconfig6 --file kdeglobals --group Sounds --key Theme " + modelData.id + " && (command -v paplay >/dev/null 2>&1 && paplay \"$HOME/.local/share/sounds/GridOS-Material/stereo/theme-demo.wav\" || true)'");
                                                root.flash("Sound theme: " + modelData.label);
                                            }
                                        }
                                    }
                                }
                            }
                        }

                        Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 1; color: root.hairline }

                        // Row 4: GRID OS Desks Switcher Enable/Disable (works live even when hidden!)
                        RowLayout {
                            Layout.fillWidth: true
                            ColumnLayout {
                                Layout.fillWidth: true
                                spacing: 1
                                Text {
                                    text: "GRID OS Desks Switcher"
                                    font.pixelSize: 13
                                    font.weight: Font.Medium
                                    color: Kirigami.Theme.textColor
                                }
                                Text {
                                    text: root.desksEnabled ? "Visible on Shelf — switch or add virtual Desks" : "Hidden from Shelf — click to re-enable anytime"
                                    font.pixelSize: 11
                                    color: Kirigami.Theme.disabledTextColor
                                }
                            }
                            Rectangle {
                                Layout.preferredWidth: 96
                                Layout.preferredHeight: 34
                                radius: 17
                                color: root.desksEnabled ? root.accentColor : (dkMa.containsMouse ? root.tileHover : root.tileBg)
                                Behavior on color { ColorAnimation { duration: 120 } }
                                Text {
                                    anchors.centerIn: parent
                                    text: root.desksEnabled ? "Enabled" : "Disabled"
                                    font.pixelSize: 12
                                    font.weight: Font.DemiBold
                                    color: root.desksEnabled ? root.accentTextColor : Kirigami.Theme.textColor
                                }
                                MouseArea {
                                    id: dkMa
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: {
                                        var next = !root.desksEnabled;
                                        root.desksEnabled = next;
                                        runner.exec("$HOME/.local/bin/gridos-shelf-toggle desks " + (next ? "on" : "off"));
                                        root.flash(next ? "GRID OS Desks enabled" : "GRID OS Desks hidden");
                                    }
                                }
                            }
                        }

                        Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 1; color: root.hairline }

                        // Row 5: GRID OS Tote Blue Indicator Dot
                        RowLayout {
                            Layout.fillWidth: true
                            ColumnLayout {
                                Layout.fillWidth: true
                                spacing: 1
                                Text {
                                    text: "GRID OS Tote Indicator Dot"
                                    font.pixelSize: 13
                                    font.weight: Font.Medium
                                    color: Kirigami.Theme.textColor
                                }
                                Text {
                                    text: root.toteDotEnabled ? "Shows accent dot when new screenshots/downloads arrive" : "Clean Shelf icon with no indicator dot"
                                    font.pixelSize: 11
                                    color: Kirigami.Theme.disabledTextColor
                                }
                            }
                            Rectangle {
                                Layout.preferredWidth: 96
                                Layout.preferredHeight: 34
                                radius: 17
                                color: root.toteDotEnabled ? root.accentColor : (tdMa.containsMouse ? root.tileHover : root.tileBg)
                                Behavior on color { ColorAnimation { duration: 120 } }
                                Text {
                                    anchors.centerIn: parent
                                    text: root.toteDotEnabled ? "Shown" : "Hidden"
                                    font.pixelSize: 12
                                    font.weight: Font.DemiBold
                                    color: root.toteDotEnabled ? root.accentTextColor : Kirigami.Theme.textColor
                                }
                                MouseArea {
                                    id: tdMa
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: {
                                        var next = !root.toteDotEnabled;
                                        root.toteDotEnabled = next;
                                        runner.exec("$HOME/.local/bin/gridos-shelf-toggle tote-dot " + (next ? "on" : "off"));
                                        root.flash(next ? "Tote dot enabled" : "Tote dot hidden");
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
