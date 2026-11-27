import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import QtQuick.Window

import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as Plasma5Support
import org.kde.plasma.networkmanagement as PlasmaNM
import org.kde.plasma.private.volume as Vol
import org.kde.plasma.private.mpris as Mpris
import org.kde.plasma.private.brightnesscontrolplugin as BrightnessPlugin
import org.kde.plasma.private.sessions as Sessions
import org.kde.plasma.workspace.dbus as DBus
import org.kde.notificationmanager as NotificationManager
import org.kde.plasma.private.clipboard as Clipboard
import org.kde.bluezqt as BluezQt
import org.kde.coreaddons as KCoreAddons
import org.kde.kitemmodels as KItemModels
import org.kde.kirigami as Kirigami

PlasmoidItem {
    id: root

    // Adaptive GRID OS Material You palette following active KDE color scheme & accent
    readonly property bool isDark: Kirigami.Theme.backgroundColor.hslLightness < 0.5
    readonly property color accentColor: Kirigami.Theme.highlightColor
    readonly property color accentTextColor: accentColor.hslLightness > 0.58 ? "#202124" : "#ffffff"
    readonly property color surfaceTile: isDark ? Qt.rgba(1, 1, 1, 0.08) : Qt.rgba(0, 0, 0, 0.055)
    readonly property color surfaceHover: isDark ? Qt.rgba(1, 1, 1, 0.14) : Qt.rgba(0, 0, 0, 0.095)
    readonly property color surfaceActive: isDark ? Qt.rgba(1, 1, 1, 0.18) : Qt.rgba(0, 0, 0, 0.12)
    readonly property color hairline: isDark ? Qt.rgba(1, 1, 1, 0.12) : Qt.rgba(0, 0, 0, 0.10)
    readonly property color shelfPillBg: root.expanded
        ? Qt.rgba(accentColor.r, accentColor.g, accentColor.b, isDark ? 0.24 : 0.16)
        : (isDark ? Qt.rgba(1, 1, 1, 0.08) : Qt.rgba(0, 0, 0, 0.06))

    property date now: new Date()
    property bool powerMenuOpen: false
    property string currentPage: "main" // "main" | "audio" | "network" | "bluetooth" | "calendar"
    property string activeAccentSlug: "blue"

    preferredRepresentation: compactRepresentation
    switchWidth: Kirigami.Units.gridUnit * 18
    switchHeight: Kirigami.Units.gridUnit * 18

    Plasmoid.title: "GRID OS Quick Settings"
    Plasmoid.icon: "preferences-system-network"

    Timer {
        interval: 1000
        running: true
        repeat: true
        triggeredOnStart: true
        onTriggered: root.now = new Date()
    }

    readonly property string timeText: Qt.formatTime(
        root.now,
        Plasmoid.configuration.use24Hour ? "HH:mm" : "h:mm AP"
    )
    readonly property string dateText: Qt.formatDate(root.now, "d MMM")
    readonly property string fullDateText: Qt.formatDate(root.now, "ddd, d MMMM")

    // =========================================================================
    // NATIVE PLASMA 6.7 SYSTEM CONTROLLERS
    // =========================================================================
    KCoreAddons.KUser { id: currentUser }
    Sessions.SessionManagement { id: session }

    Plasma5Support.DataSource {
        id: executable
        engine: "executable"
        connectedSources: []
        onNewData: function(sourceName, data) { disconnectSource(sourceName); }
        function exec(cmd) { connectSource(cmd); }
    }

    // MPRIS Media Player ("Now Playing")
    Mpris.Mpris2Model { id: mprisModel }
    readonly property var currentPlayer: mprisModel.currentPlayer
    readonly property bool hasMedia: currentPlayer !== null && currentPlayer !== undefined
                                     && ((currentPlayer.track || "").length > 0 || currentPlayer.playbackStatus > Mpris.PlaybackStatus.Stopped)
    readonly property bool mediaPlaying: hasMedia && currentPlayer.playbackStatus === Mpris.PlaybackStatus.Playing

    // NetworkManager (Wi-Fi / Ethernet)
    PlasmaNM.ConnectionIcon { id: netIcon }
    PlasmaNM.Handler { id: netHandler }
    PlasmaNM.NetworkStatus { id: netStatus }
    PlasmaNM.EnabledConnections { id: netEnabled }
    PlasmaNM.AvailableDevices { id: netDevices }

    readonly property bool wifiAvailable: netDevices.wirelessDeviceAvailable && netEnabled.wirelessHwEnabled
    readonly property bool wifiEnabled: wifiAvailable && !PlasmaNM.Configuration.airplaneModeEnabled && netEnabled.wirelessEnabled
    readonly property bool netConnected: (netStatus.activeConnections || "").length > 0
    readonly property string netTitle: wifiAvailable ? "Wi-Fi" : "Network"
    readonly property string netSubtitle: {
        if (PlasmaNM.Configuration.airplaneModeEnabled) return "Airplane mode";
        if (netConnected) {
            var raw = netStatus.activeConnections || "";
            var first = raw.split("\n")[0];
            if (first.indexOf(":") !== -1) {
                var parts = first.split(":");
                first = parts[parts.length - 1].trim();
            }
            first = first.replace(/^Connected to\s+/i, "").trim();
            return first || "Connected";
        }
        if (wifiAvailable) return wifiEnabled ? "On · Disconnected" : "Off";
        return "Disconnected";
    }
    readonly property string netGlyph: netIcon.connectionIcon || (netConnected ? "network-wired-symbolic" : "network-wireless-disconnected-symbolic")

    function toggleNetwork() {
        if (wifiAvailable) {
            if (PlasmaNM.Configuration.airplaneModeEnabled) {
                netHandler.enableAirplaneMode(false);
                PlasmaNM.Configuration.airplaneModeEnabled = false;
                netHandler.enableWireless(true);
            } else {
                netHandler.enableWireless(!wifiEnabled);
            }
        } else {
            root.currentPage = "network";
        }
    }

    // Bluetooth (BluezQt)
    readonly property bool btAvailable: BluezQt.Manager.adapters.length > 0
    readonly property bool btActive: !BluezQt.Manager.bluetoothBlocked && BluezQt.Manager.bluetoothOperational
    readonly property string btSubtitle: {
        if (!btAvailable) return "Unavailable";
        if (!btActive) return "Off";
        if (BluezQt.Manager.connectedDevices.length > 0) {
            return BluezQt.Manager.connectedDevices[0].name || "Connected";
        }
        return "On";
    }
    readonly property string btGlyph: {
        if (BluezQt.Manager.connectedDevices.length > 0) return "network-bluetooth-activated-symbolic";
        return btActive ? "network-bluetooth-symbolic" : "network-bluetooth-inactive-symbolic";
    }

    function toggleBluetooth() {
        if (!btAvailable) {
            root.currentPage = "bluetooth";
            return;
        }
        var enable = !btActive;
        BluezQt.Manager.bluetoothBlocked = !enable;
        for (var i = 0; i < BluezQt.Manager.adapters.length; ++i) {
            BluezQt.Manager.adapters[i].powered = enable;
        }
    }

    // Night Light (Plasma 6.4+ DBus.Properties + NightLightInhibitor)
    DBus.Properties {
        id: nightLightDbus
        busType: DBus.BusType.Session
        service: "org.kde.KWin.NightLight"
        path: "/org/kde/KWin/NightLight"
        iface: "org.kde.KWin.NightLight"
    }
    readonly property bool nightLightEnabled: Boolean(nightLightDbus.properties.enabled)
    readonly property bool nightLightRunning: Boolean(nightLightDbus.properties.running)
    readonly property bool nightLightInhibited: Boolean(nightLightDbus.properties.inhibited) || BrightnessPlugin.NightLightInhibitor.inhibited
    readonly property bool nightLightActive: nightLightEnabled && nightLightRunning && !nightLightInhibited
    readonly property string nightLightSubtitle: {
        if (!nightLightEnabled) return "Configure";
        if (nightLightInhibited) return "Paused";
        if (nightLightRunning) {
            var temp = Number(nightLightDbus.properties.currentTemperature || 0);
            return temp > 0 ? (temp + "K") : "On";
        }
        return "Scheduled";
    }

    function toggleNightLight() {
        if (!nightLightEnabled) {
            executable.exec("kcmshell6 kcm_nightlight");
            root.expanded = false;
        } else {
            BrightnessPlugin.NightLightInhibitor.toggleInhibition();
        }
    }

    // Do Not Disturb + Live Notification Center Model
    NotificationManager.Settings { id: notifSettings }
    NotificationManager.Notifications {
        id: notifHistoryModel
        showExpired: true
        showDismissed: false
        showNotifications: true
        showJobs: false
        urgencies: NotificationManager.Notifications.LowUrgency
                   | NotificationManager.Notifications.NormalUrgency
                   | NotificationManager.Notifications.CriticalUrgency
        sortMode: NotificationManager.Notifications.SortByDate
        sortOrder: Qt.DescendingOrder
        groupMode: NotificationManager.Notifications.GroupDisabled
    }
    readonly property int notificationCount: notifHistoryModel.count || 0

    // Native Plasma 6 Clipboard History Model (instant, live, zero subprocesses)
    Clipboard.HistoryModel {
        id: clipHistoryModel
    }
    readonly property bool dndActive: {
        if (!NotificationManager.Server.valid) return false;
        var until = notifSettings.notificationsInhibitedUntil;
        if (until && !isNaN(until.getTime()) && Date.now() < until.getTime()) return true;
        if (notifSettings.notificationsInhibitedByApplication) return true;
        return false;
    }

    function toggleDnd() {
        if (dndActive) {
            notifSettings.notificationsInhibitedUntil = undefined;
            notifSettings.revokeApplicationInhibitions();
            notifSettings.screensMirrored = false;
            notifSettings.save();
        } else {
            var d = new Date();
            d.setFullYear(d.getFullYear() + 1);
            notifSettings.notificationsInhibitedUntil = d;
            notifSettings.save();
        }
    }

    // Audio Volume (0–150% over-amplification)
    readonly property var audioSink: Vol.PreferredDevice.sink
    readonly property bool audioAvailable: audioSink !== null && audioSink !== undefined && audioSink.name !== "auto_null"
    readonly property int maxVolumePct: Plasmoid.configuration.raiseMaxVolume ? 150 : 100
    readonly property int volumePct: audioAvailable ? Math.max(0, Math.min(150, Math.round(audioSink.volume / Vol.PulseAudio.NormalVolume * 100))) : 0
    readonly property bool audioMuted: audioAvailable ? audioSink.muted : true
    readonly property bool audioBoosted: !audioMuted && volumePct > 100
    readonly property color volumeActiveColor: audioBoosted ? (isDark ? "#fdd663" : "#e37400") : accentColor
    readonly property string volumeGlyph: {
        if (!audioAvailable || audioMuted || volumePct <= 0) return "audio-volume-muted-symbolic";
        if (volumePct <= 30) return "audio-volume-low-symbolic";
        if (volumePct <= 70) return "audio-volume-medium-symbolic";
        return "audio-volume-high-symbolic";
    }

    function setVolumePercent(pct) {
        if (!audioAvailable) return;
        var clamped = Math.max(0, Math.min(maxVolumePct, Math.round(pct)));
        audioSink.muted = (clamped === 0);
        audioSink.volume = Math.round(Vol.PulseAudio.NormalVolume * (clamped / 100.0));
    }

    function toggleRaiseMaxVolume() {
        var nextVal = !Plasmoid.configuration.raiseMaxVolume;
        Plasmoid.configuration.raiseMaxVolume = nextVal;
        if (!nextVal && volumePct > 100) {
            setVolumePercent(100);
        }
        executable.exec("kwriteconfig6 --file plasmaparc --group General --key RaiseMaximumVolume " + (nextVal ? "true" : "false"));
    }

    function toggleMute() {
        if (!audioAvailable) return;
        audioSink.muted = !audioSink.muted;
    }

    // Screen Brightness
    BrightnessPlugin.ScreenBrightnessControl {
        id: sbControl
        isSilent: false
    }
    property var mainDisplay: null

    function refreshBrightness() {
        if (!sbControl.displays || sbControl.displays.rowCount() === 0) {
            mainDisplay = null;
            return;
        }
        var target = sbControl.displays;
        var labelRole = target.KItemModels.KRoleNames.role("label");
        var brightnessRole = target.KItemModels.KRoleNames.role("brightness");
        var maxBrightnessRole = target.KItemModels.KRoleNames.role("maxBrightness");
        var displayNameRole = target.KItemModels.KRoleNames.role("displayName");
        var idx = target.index(0, 0);
        var maxB = target.data(idx, maxBrightnessRole) || 100;
        var curB = target.data(idx, brightnessRole) || 0;
        mainDisplay = {
            displayName: target.data(idx, displayNameRole) || "",
            label: target.data(idx, labelRole) || "Display",
            brightness: curB,
            maxBrightness: maxB
        };
    }

    Connections {
        target: sbControl.displays
        function onDataChanged() { root.refreshBrightness(); }
        function onModelReset() { root.refreshBrightness(); }
        function onRowsInserted() { root.refreshBrightness(); }
        function onRowsRemoved() { root.refreshBrightness(); }
    }

    Component.onCompleted: refreshBrightness()

    onExpandedChanged: {
        if (!root.expanded) {
            powerMenuOpen = false;
            currentPage = "main";
        } else {
            refreshBrightness();
        }
    }

    // =========================================================================
    // COMPACT REPRESENTATION: GRID OS Unified Status Pill on Shelf
    // =========================================================================
    compactRepresentation: Item {
        id: statusPillContainer
        Layout.minimumWidth: pillRow.implicitWidth + 24
        Layout.preferredWidth: pillRow.implicitWidth + 24
        Layout.minimumHeight: 34
        Layout.preferredHeight: 36

        Rectangle {
            id: pillBg
            anchors.centerIn: parent
            width: parent.width
            height: Math.min(parent.height, 36)
            radius: Math.round(height / 2)
            color: pillArea.pressed
                   ? root.surfaceActive
                   : (pillArea.containsMouse ? root.surfaceHover : root.shelfPillBg)
            border.width: root.expanded ? 1 : 0
            border.color: root.accentColor
            Behavior on color { ColorAnimation { duration: 130 } }

            RowLayout {
                id: pillRow
                anchors.centerIn: parent
                spacing: 8

                Text {
                    visible: Plasmoid.configuration.showDate
                    text: root.dateText
                    font.pixelSize: 12
                    font.weight: Font.Medium
                    color: Kirigami.Theme.textColor
                    opacity: 0.86
                }

                Rectangle {
                    visible: Plasmoid.configuration.showDate
                    width: 3
                    height: 3
                    radius: 2
                    color: Kirigami.Theme.textColor
                    opacity: 0.45
                }

                Text {
                    text: root.timeText
                    font.pixelSize: 13
                    font.weight: Font.DemiBold
                    color: Kirigami.Theme.textColor
                }

                Rectangle {
                    visible: Plasmoid.configuration.showStatusIcons
                    width: 1
                    height: 14
                    color: root.hairline
                }

                Kirigami.Icon {
                    visible: Plasmoid.configuration.showStatusIcons && root.dndActive
                    source: "notifications-disabled"
                    Layout.preferredWidth: 15
                    Layout.preferredHeight: 15
                    color: root.accentColor
                    isMask: true
                }

                // Live GRID OS Notification Count Pill Badge on Shelf (click opens Notification Center directly!)
                Rectangle {
                    id: notifBadge
                    visible: Plasmoid.configuration.showStatusIcons && !root.dndActive && root.notificationCount > 0
                    Layout.preferredWidth: Math.max(20, notifBadgeTxt.implicitWidth + 10)
                    Layout.preferredHeight: 19
                    radius: 10
                    z: 5
                    color: notifBadgeMa.containsMouse ? Qt.lighter(root.accentColor, 1.12) : root.accentColor
                    Behavior on color { ColorAnimation { duration: 110 } }

                    Text {
                        id: notifBadgeTxt
                        anchors.centerIn: parent
                        text: root.notificationCount > 9 ? "9+" : ("" + root.notificationCount)
                        font.pixelSize: 10
                        font.weight: Font.Bold
                        color: root.accentTextColor
                    }

                    MouseArea {
                        id: notifBadgeMa
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: {
                            if (root.expanded && root.currentPage === "notifications") {
                                root.expanded = false;
                            } else {
                                root.currentPage = "notifications";
                                root.expanded = true;
                            }
                        }
                    }
                }

                Kirigami.Icon {
                    visible: Plasmoid.configuration.showStatusIcons
                    source: root.netGlyph
                    Layout.preferredWidth: 16
                    Layout.preferredHeight: 16
                    color: Kirigami.Theme.textColor
                    isMask: true
                }

                Kirigami.Icon {
                    visible: Plasmoid.configuration.showStatusIcons && root.audioAvailable
                    source: root.volumeGlyph
                    Layout.preferredWidth: 16
                    Layout.preferredHeight: 16
                    color: root.audioMuted ? Kirigami.Theme.disabledTextColor : (root.audioBoosted ? root.volumeActiveColor : Kirigami.Theme.textColor)
                    isMask: true
                }
            }
        }

        MouseArea {
            id: pillArea
            anchors.fill: parent
            hoverEnabled: true
            acceptedButtons: Qt.LeftButton | Qt.MiddleButton
            cursorShape: Qt.PointingHandCursor
            onClicked: function(mouse) {
                if (mouse.button === Qt.MiddleButton) {
                    root.toggleMute();
                } else {
                    root.expanded = !root.expanded;
                }
            }
        }

        WheelHandler {
            onWheel: function(event) {
                if (!root.audioAvailable) return;
                var step = event.angleDelta.y > 0 ? 5 : -5;
                root.setVolumePercent(root.volumePct + step);
            }
        }
    }

    // =========================================================================
    // FULL REPRESENTATION: GRID OS Quick Settings Bubble + Drill-Down Sub-Pages
    // =========================================================================
    fullRepresentation: Item {
        id: qsPopup
        readonly property int maxAvailHeight: Math.max(460, Math.min(740, (Screen.desktopAvailableHeight > 0 ? Screen.desktopAvailableHeight - 96 : 680)))
        readonly property int targetHeight: Math.min(maxAvailHeight, Math.max(360, rootCol.implicitHeight + 28))

        implicitWidth: 392
        implicitHeight: targetHeight
        Layout.minimumWidth: 382
        Layout.preferredWidth: 392
        Layout.maximumWidth: 420
        Layout.minimumHeight: targetHeight
        Layout.preferredHeight: targetHeight
        Layout.maximumHeight: targetHeight

        // Reusable Material You Split Pill Tile (Left toggles, optional Right chevron drills in!)
        component QuickTile: Rectangle {
            id: tile
            property string iconName: ""
            property string title: ""
            property string subtitle: ""
            property bool active: false
            property bool expandable: false
            signal clicked()
            signal drillDown()
            signal rightClicked()

            Layout.fillWidth: true
            Layout.preferredHeight: 52
            radius: 26
            color: tile.active
                   ? root.accentColor
                   : (tileMa.pressed ? root.surfaceActive : (tileMa.containsMouse ? root.surfaceHover : root.surfaceTile))
            Behavior on color { ColorAnimation { duration: 140 } }

            RowLayout {
                anchors.fill: parent
                anchors.leftMargin: 13
                anchors.rightMargin: tile.expandable ? 6 : 13
                spacing: 8

                Kirigami.Icon {
                    source: tile.iconName
                    Layout.preferredWidth: 20
                    Layout.preferredHeight: 20
                    isMask: true
                    color: tile.active ? root.accentTextColor : Kirigami.Theme.textColor
                }

                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 1

                    Text {
                        Layout.fillWidth: true
                        text: tile.title
                        elide: Text.ElideRight
                        font.pixelSize: 13
                        font.weight: Font.DemiBold
                        color: tile.active ? root.accentTextColor : Kirigami.Theme.textColor
                    }
                    Text {
                        Layout.fillWidth: true
                        text: tile.subtitle
                        visible: text.length > 0
                        elide: Text.ElideRight
                        font.pixelSize: 11
                        color: tile.active ? root.accentTextColor : Kirigami.Theme.disabledTextColor
                        opacity: tile.active ? 0.85 : 1.0
                    }
                }

                // Right GRID OS drill-down chevron button
                Rectangle {
                    visible: tile.expandable
                    width: 28
                    height: 36
                    radius: 14
                    z: 2
                    color: chevMa.containsMouse
                           ? (tile.active ? Qt.rgba(0, 0, 0, 0.14) : root.surfaceActive)
                           : "transparent"

                    Kirigami.Icon {
                        anchors.centerIn: parent
                        width: 14
                        height: 14
                        source: "go-next"
                        isMask: true
                        color: tile.active ? root.accentTextColor : Kirigami.Theme.disabledTextColor
                    }

                    MouseArea {
                        id: chevMa
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: tile.drillDown()
                    }
                }
            }

            MouseArea {
                id: tileMa
                anchors.fill: parent
                hoverEnabled: true
                acceptedButtons: Qt.LeftButton | Qt.RightButton
                cursorShape: Qt.PointingHandCursor
                onClicked: function(mouse) {
                    if (mouse.button === Qt.RightButton) {
                        tile.rightClicked();
                    } else {
                        tile.clicked();
                    }
                }
            }
        }

        // Reusable Circular Header Button
        component CircleBtn: Rectangle {
            id: cbtn
            property string iconName: ""
            property string tip: ""
            property bool toggled: false
            signal clicked()

            width: 34
            height: 34
            radius: 17
            color: cbtn.toggled
                   ? root.accentColor
                   : (cma.pressed ? root.surfaceActive : (cma.containsMouse ? root.surfaceHover : root.surfaceTile))
            Behavior on color { ColorAnimation { duration: 120 } }

            Kirigami.Icon {
                anchors.centerIn: parent
                width: 18
                height: 18
                source: cbtn.iconName
                isMask: true
                color: cbtn.toggled ? root.accentTextColor : Kirigami.Theme.textColor
            }

            QQC2.ToolTip.visible: cma.containsMouse
            QQC2.ToolTip.text: cbtn.tip
            QQC2.ToolTip.delay: 350

            MouseArea {
                id: cma
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: cbtn.clicked()
            }
        }

        Flickable {
            id: qsFlick
            anchors.fill: parent
            anchors.margins: 14
            contentWidth: width
            contentHeight: rootCol.implicitHeight
            clip: true
            boundsBehavior: Flickable.StopAtBounds
            interactive: contentHeight > height

            QQC2.ScrollBar.vertical: QQC2.ScrollBar {
                policy: qsFlick.contentHeight > qsFlick.height ? QQC2.ScrollBar.AsNeeded : QQC2.ScrollBar.AlwaysOff
            }

            ColumnLayout {
                id: rootCol
                width: qsFlick.width
                spacing: 10

            // =================================================================
            // SUB-PAGE NAVIGATION BAR (visible when inside Audio/Network/BT/Cal)
            // =================================================================
            RowLayout {
                visible: root.currentPage !== "main"
                Layout.fillWidth: true
                spacing: 10

                CircleBtn {
                    iconName: "go-previous"
                    tip: "Back to Quick Settings"
                    onClicked: root.currentPage = "main"
                }

                Text {
                    Layout.fillWidth: true
                    text: {
                        if (root.currentPage === "audio") return "Audio & Mixer";
                        if (root.currentPage === "network") return "Networks";
                        if (root.currentPage === "bluetooth") return "Bluetooth Devices";
                        if (root.currentPage === "calendar") return "Calendar";
                        if (root.currentPage === "notifications") return "Notifications (" + root.notificationCount + ")";
                        if (root.currentPage === "clipboard") return "Clipboard (" + clipHistoryModel.count + ")";
                        return "";
                    }
                    font.pixelSize: 15
                    font.weight: Font.DemiBold
                    color: Kirigami.Theme.textColor
                }
            }

            // Sub-Page Loaders
            CalendarCard {
                visible: root.currentPage === "calendar"
                Layout.fillWidth: true
                isDark: root.isDark
                accentColor: root.accentColor
                accentTextColor: root.accentTextColor
                surfaceTile: root.surfaceTile
                surfaceHover: root.surfaceHover
                hairline: root.hairline
            }

            AudioMixerPage {
                visible: root.currentPage === "audio"
                Layout.fillWidth: true
                isDark: root.isDark
                accentColor: root.accentColor
                accentTextColor: root.accentTextColor
                surfaceTile: root.surfaceTile
                surfaceHover: root.surfaceHover
                hairline: root.hairline
                maxVolumePct: root.maxVolumePct
                onOpenAudioSettings: {
                    root.expanded = false;
                    executable.exec("kcmshell6 kcm_pulseaudio");
                }
            }

            NetworkListPage {
                visible: root.currentPage === "network"
                Layout.fillWidth: true
                isDark: root.isDark
                accentColor: root.accentColor
                surfaceTile: root.surfaceTile
                surfaceHover: root.surfaceHover
                handler: netHandler
                onOpenNetworkSettings: {
                    root.expanded = false;
                    executable.exec("kcmshell6 kcm_networkmanagement");
                }
            }

            BluetoothListPage {
                visible: root.currentPage === "bluetooth"
                Layout.fillWidth: true
                isDark: root.isDark
                accentColor: root.accentColor
                surfaceTile: root.surfaceTile
                surfaceHover: root.surfaceHover
                onPairNewDevice: {
                    root.expanded = false;
                    executable.exec("bluedevil-wizard");
                }
                onOpenBluetoothSettings: {
                    root.expanded = false;
                    executable.exec("kcmshell6 kcm_bluetooth");
                }
            }

            NotificationCenterPage {
                visible: root.currentPage === "notifications"
                Layout.fillWidth: true
                isDark: root.isDark
                accentColor: root.accentColor
                surfaceTile: root.surfaceTile
                surfaceHover: root.surfaceHover
                hairline: root.hairline
                notifModel: notifHistoryModel
                dndActive: root.dndActive
                onToggleDnd: root.toggleDnd()
                onOpenNotificationSettings: {
                    root.expanded = false;
                    executable.exec("kcmshell6 kcm_notifications");
                }
            }

            ClipboardPage {
                visible: root.currentPage === "clipboard"
                Layout.fillWidth: true
                isDark: root.isDark
                accentColor: root.accentColor
                surfaceTile: root.surfaceTile
                surfaceHover: root.surfaceHover
                hairline: root.hairline
                clipModel: clipHistoryModel
            }

            // =================================================================
            // MAIN QUICK SETTINGS VIEW
            // =================================================================
            ColumnLayout {
                visible: root.currentPage === "main"
                Layout.fillWidth: true
                spacing: 10

                // 1. TOP HEADER: Circular User Avatar + Clickable Date Pill (opens Calendar!) + Lock / Power / Settings
                RowLayout {
                    Layout.fillWidth: true
                    spacing: 10

                    Rectangle {
                        width: 38
                        height: 38
                        radius: 19
                        color: root.surfaceTile
                        border.width: 1
                        border.color: root.hairline
                        clip: true

                        Kirigami.Icon {
                            anchors.centerIn: parent
                            width: 22
                            height: 22
                            source: currentUser.faceIconUrl.toString().length > 0 ? currentUser.faceIconUrl : "user-identity"
                        }
                    }

                    // Clickable User/Date badge -> opens GRID OS Month Calendar!
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 38
                        radius: 14
                        color: dateHeaderMa.containsMouse ? root.surfaceHover : "transparent"

                        ColumnLayout {
                            anchors.fill: parent
                            anchors.leftMargin: 6
                            anchors.rightMargin: 6
                            spacing: 0

                            Text {
                                text: currentUser.fullName || currentUser.loginName || "GRID OS"
                                font.pixelSize: 13
                                font.weight: Font.DemiBold
                                color: Kirigami.Theme.textColor
                                elide: Text.ElideRight
                                Layout.fillWidth: true
                            }
                            RowLayout {
                                spacing: 4
                                Text {
                                    text: root.fullDateText
                                    font.pixelSize: 11
                                    color: root.accentColor
                                    elide: Text.ElideRight
                                }
                                Kirigami.Icon {
                                    source: "go-next"
                                    Layout.preferredWidth: 11
                                    Layout.preferredHeight: 11
                                    isMask: true
                                    color: root.accentColor
                                }
                            }
                        }

                        QQC2.ToolTip.visible: dateHeaderMa.containsMouse
                        QQC2.ToolTip.text: "Open Calendar"
                        QQC2.ToolTip.delay: 300

                        MouseArea {
                            id: dateHeaderMa
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: root.currentPage = "calendar"
                        }
                    }

                    CircleBtn {
                        iconName: "draw-brush-symbolic"
                        tip: "Wallpaper & Style Hub"
                        onClicked: {
                            root.expanded = false;
                            executable.exec("plasmawindowed org.gridos.personalize");
                        }
                    }
                    CircleBtn {
                        iconName: "system-lock-screen-symbolic"
                        tip: "Lock screen"
                        visible: session.canLock
                        onClicked: { root.expanded = false; session.lock(); }
                    }
                    CircleBtn {
                        iconName: "system-shutdown-symbolic"
                        tip: "Power options"
                        toggled: root.powerMenuOpen
                        onClicked: root.powerMenuOpen = !root.powerMenuOpen
                    }
                    CircleBtn {
                        iconName: "configure-symbolic"
                        tip: "System Settings"
                        onClicked: {
                            root.expanded = false;
                            executable.exec("systemsettings");
                        }
                    }
                }

                // Expandable inline GRID OS Power Strip
                Rectangle {
                    visible: root.powerMenuOpen
                    Layout.fillWidth: true
                    Layout.preferredHeight: 46
                    radius: 23
                    color: root.surfaceTile
                    border.width: 1
                    border.color: root.hairline

                    RowLayout {
                        anchors.fill: parent
                        anchors.leftMargin: 8
                        anchors.rightMargin: 8
                        spacing: 6

                        component PowerChip: Rectangle {
                            id: pchip
                            property string label: ""
                            property string iconName: ""
                            signal clicked()
                            Layout.fillWidth: true
                            Layout.preferredHeight: 32
                            radius: 16
                            color: pma.pressed ? root.surfaceActive : (pma.containsMouse ? root.surfaceHover : "transparent")
                            RowLayout {
                                anchors.centerIn: parent
                                spacing: 5
                                Kirigami.Icon {
                                    source: pchip.iconName
                                    Layout.preferredWidth: 15
                                    Layout.preferredHeight: 15
                                    isMask: true
                                    color: Kirigami.Theme.textColor
                                }
                                Text {
                                    text: pchip.label
                                    font.pixelSize: 11
                                    font.weight: Font.Medium
                                    color: Kirigami.Theme.textColor
                                }
                            }
                            MouseArea {
                                id: pma
                                anchors.fill: parent
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor
                                onClicked: pchip.clicked()
                            }
                        }

                        PowerChip {
                            iconName: "system-suspend"
                            label: "Sleep"
                            visible: session.canSuspend
                            onClicked: { root.expanded = false; session.suspend(); }
                        }
                        PowerChip {
                            iconName: "system-reboot"
                            label: "Restart"
                            visible: session.canReboot
                            onClicked: { root.expanded = false; session.requestReboot(); }
                        }
                        PowerChip {
                            iconName: "system-shutdown"
                            label: "Power off"
                            visible: session.canShutdown
                            onClicked: { root.expanded = false; session.requestShutdown(); }
                        }
                        PowerChip {
                            iconName: "system-log-out"
                            label: "Sign out"
                            visible: session.canLogout
                            onClicked: { root.expanded = false; session.requestLogout(); }
                        }
                    }
                }

                // 1B. LIVE UNREAD NOTIFICATIONS BANNER (1 click opens Notification Center immediately!)
                Rectangle {
                    visible: root.notificationCount > 0
                    Layout.fillWidth: true
                    Layout.preferredHeight: 42
                    radius: 21
                    color: notifBannerMa.pressed
                           ? Qt.rgba(root.accentColor.r, root.accentColor.g, root.accentColor.b, root.isDark ? 0.34 : 0.24)
                           : (notifBannerMa.containsMouse
                              ? Qt.rgba(root.accentColor.r, root.accentColor.g, root.accentColor.b, root.isDark ? 0.28 : 0.19)
                              : Qt.rgba(root.accentColor.r, root.accentColor.g, root.accentColor.b, root.isDark ? 0.20 : 0.13))
                    border.width: 1
                    border.color: Qt.rgba(root.accentColor.r, root.accentColor.g, root.accentColor.b, 0.42)
                    Behavior on color { ColorAnimation { duration: 130 } }

                    RowLayout {
                        anchors.fill: parent
                        anchors.leftMargin: 12
                        anchors.rightMargin: 12
                        spacing: 10

                        Rectangle {
                            Layout.preferredWidth: 28
                            Layout.preferredHeight: 28
                            radius: 14
                            color: root.accentColor
                            Kirigami.Icon {
                                anchors.centerIn: parent
                                width: 15
                                height: 15
                                source: "notifications"
                                isMask: true
                                color: root.accentTextColor
                            }
                        }

                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 0
                            Text {
                                text: root.notificationCount === 1
                                      ? "1 unread notification"
                                      : (root.notificationCount + " unread notifications")
                                font.pixelSize: 12
                                font.weight: Font.DemiBold
                                color: Kirigami.Theme.textColor
                                elide: Text.ElideRight
                                Layout.fillWidth: true
                            }
                            Text {
                                text: "Click to read, act on, or clear"
                                font.pixelSize: 10
                                color: Kirigami.Theme.disabledTextColor
                                elide: Text.ElideRight
                                Layout.fillWidth: true
                            }
                        }

                        RowLayout {
                            spacing: 3
                            Text {
                                text: "View"
                                font.pixelSize: 11
                                font.weight: Font.DemiBold
                                color: root.accentColor
                            }
                            Kirigami.Icon {
                                source: "go-next"
                                Layout.preferredWidth: 13
                                Layout.preferredHeight: 13
                                isMask: true
                                color: root.accentColor
                            }
                        }
                    }

                    MouseArea {
                        id: notifBannerMa
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: root.currentPage = "notifications"
                    }
                }

                // 2. 2-COLUMN MATERIAL YOU PILL TOGGLE GRID
                GridLayout {
                    Layout.fillWidth: true
                    columns: 2
                    columnSpacing: 10
                    rowSpacing: 10

                    QuickTile {
                        iconName: root.netGlyph
                        title: root.netTitle
                        subtitle: root.netSubtitle
                        active: root.wifiAvailable ? root.wifiEnabled : root.netConnected
                        expandable: true
                        onClicked: root.toggleNetwork()
                        onDrillDown: root.currentPage = "network"
                        onRightClicked: root.currentPage = "network"
                    }

                    QuickTile {
                        iconName: root.btGlyph
                        title: "Bluetooth"
                        subtitle: root.btSubtitle
                        active: root.btActive
                        expandable: true
                        onClicked: root.toggleBluetooth()
                        onDrillDown: root.currentPage = "bluetooth"
                        onRightClicked: root.currentPage = "bluetooth"
                    }

                    QuickTile {
                        iconName: "redshift-status-on-symbolic"
                        title: "Night Light"
                        subtitle: root.nightLightSubtitle
                        active: root.nightLightActive
                        onClicked: root.toggleNightLight()
                        onRightClicked: {
                            root.expanded = false;
                            executable.exec("kcmshell6 kcm_nightlight");
                        }
                    }

                    QuickTile {
                        iconName: root.dndActive ? "notifications-disabled" : "notifications-symbolic"
                        title: "Notifications"
                        subtitle: root.dndActive
                                  ? "Muted (DND) · View"
                                  : (root.notificationCount > 0 ? (root.notificationCount + " unread · View") : "View inbox")
                        active: root.dndActive || root.notificationCount > 0
                        expandable: true
                        onClicked: root.currentPage = "notifications"
                        onDrillDown: root.currentPage = "notifications"
                        onRightClicked: root.toggleDnd()
                    }

                    QuickTile {
                        iconName: "contrast-symbolic"
                        title: "Dark Theme"
                        subtitle: root.isDark ? "On · Material Dark" : "Off · Material Light"
                        active: root.isDark
                        onClicked: executable.exec("$HOME/.local/bin/gridos-theme-switch --toggle")
                    }

                    QuickTile {
                        iconName: "edit-paste-symbolic"
                        title: "Clipboard"
                        subtitle: clipHistoryModel.count > 0
                                  ? (clipHistoryModel.count === 1 ? "1 item" : (clipHistoryModel.count + " items"))
                                  : "Empty"
                        active: false
                        expandable: true
                        onClicked: root.currentPage = "clipboard"
                        onDrillDown: root.currentPage = "clipboard"
                        onRightClicked: root.currentPage = "clipboard"
                    }
                }

                // 2B. QUICK SCREEN CAPTURE STRIP (pairs directly with GRID OS Tote!)
                Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 38
                    radius: 19
                    color: root.surfaceTile
                    border.width: 1
                    border.color: root.hairline

                    RowLayout {
                        anchors.fill: parent
                        anchors.leftMargin: 12
                        anchors.rightMargin: 6
                        spacing: 6

                        Kirigami.Icon {
                            source: "camera-photo-symbolic"
                            Layout.preferredWidth: 16
                            Layout.preferredHeight: 16
                            isMask: true
                            color: root.accentColor
                        }
                        Text {
                            text: "Capture"
                            font.pixelSize: 12
                            font.weight: Font.DemiBold
                            color: Kirigami.Theme.textColor
                            Layout.fillWidth: true
                        }

                        Repeater {
                            model: [
                                { label: "Region", cmd: "spectacle -r" },
                                { label: "Window", cmd: "spectacle -a" },
                                { label: "Screen", cmd: "spectacle -f -b -n" }
                            ]
                            delegate: Rectangle {
                                Layout.preferredWidth: capTxt.implicitWidth + 18
                                Layout.preferredHeight: 28
                                radius: 14
                                color: capMa.pressed ? root.surfaceActive : (capMa.containsMouse ? root.surfaceHover : Qt.rgba(root.accentColor.r, root.accentColor.g, root.accentColor.b, root.isDark ? 0.16 : 0.11))
                                Behavior on color { ColorAnimation { duration: 110 } }
                                Text {
                                    id: capTxt
                                    anchors.centerIn: parent
                                    text: modelData.label
                                    font.pixelSize: 11
                                    font.weight: Font.DemiBold
                                    color: root.accentColor
                                }
                                MouseArea {
                                    id: capMa
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: {
                                        root.expanded = false;
                                        executable.exec(modelData.cmd);
                                    }
                                }
                            }
                        }
                    }
                }

                // 3. INLINE GRID OS "NOW PLAYING" MEDIA CARD (auto-visible when media active!)
                Rectangle {
                    visible: root.hasMedia
                    Layout.fillWidth: true
                    Layout.preferredHeight: 62
                    radius: 18
                    color: root.surfaceTile
                    border.width: 1
                    border.color: root.hairline

                    RowLayout {
                        anchors.fill: parent
                        anchors.leftMargin: 10
                        anchors.rightMargin: 10
                        spacing: 10

                        // Rounded Album Art
                        Rectangle {
                            width: 48
                            height: 48
                            radius: 14
                            color: Qt.rgba(root.accentColor.r, root.accentColor.g, root.accentColor.b, 0.22)
                            clip: true

                            Image {
                                anchors.fill: parent
                                source: (root.currentPlayer && root.currentPlayer.artUrl) ? root.currentPlayer.artUrl : ""
                                fillMode: Image.PreserveAspectCrop
                                visible: status === Image.Ready
                            }
                            Kirigami.Icon {
                                anchors.centerIn: parent
                                width: 22
                                height: 22
                                source: "media-playback-playing"
                                isMask: true
                                color: root.accentColor
                                visible: !(root.currentPlayer && root.currentPlayer.artUrl)
                            }
                        }

                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 2

                            Text {
                                Layout.fillWidth: true
                                text: root.currentPlayer ? (root.currentPlayer.track || root.currentPlayer.identity || "Now Playing") : ""
                                elide: Text.ElideRight
                                font.pixelSize: 12
                                font.weight: Font.DemiBold
                                color: Kirigami.Theme.textColor
                            }
                            Text {
                                Layout.fillWidth: true
                                text: root.currentPlayer ? (root.currentPlayer.artist || root.currentPlayer.identity || "") : ""
                                elide: Text.ElideRight
                                font.pixelSize: 11
                                color: Kirigami.Theme.disabledTextColor
                            }
                        }

                        // Previous / Play-Pause / Next buttons
                        RowLayout {
                            spacing: 4

                            Rectangle {
                                width: 30
                                height: 30
                                radius: 15
                                color: prevMedMa.containsMouse ? root.surfaceHover : "transparent"
                                opacity: (root.currentPlayer && root.currentPlayer.canGoPrevious) ? 1.0 : 0.35
                                Kirigami.Icon {
                                    anchors.centerIn: parent
                                    width: 15
                                    height: 15
                                    source: "media-skip-backward"
                                    isMask: true
                                    color: Kirigami.Theme.textColor
                                }
                                MouseArea {
                                    id: prevMedMa
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: if (root.currentPlayer && root.currentPlayer.canGoPrevious) root.currentPlayer.Previous()
                                }
                            }

                            Rectangle {
                                width: 34
                                height: 34
                                radius: 17
                                color: root.accentColor
                                Kirigami.Icon {
                                    anchors.centerIn: parent
                                    width: 16
                                    height: 16
                                    source: root.mediaPlaying ? "media-playback-pause" : "media-playback-start"
                                    isMask: true
                                    color: root.accentTextColor
                                }
                                MouseArea {
                                    anchors.fill: parent
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: if (root.currentPlayer) root.currentPlayer.PlayPause()
                                }
                            }

                            Rectangle {
                                width: 30
                                height: 30
                                radius: 15
                                color: nextMedMa.containsMouse ? root.surfaceHover : "transparent"
                                opacity: (root.currentPlayer && root.currentPlayer.canGoNext) ? 1.0 : 0.35
                                Kirigami.Icon {
                                    anchors.centerIn: parent
                                    width: 15
                                    height: 15
                                    source: "media-skip-forward"
                                    isMask: true
                                    color: Kirigami.Theme.textColor
                                }
                                MouseArea {
                                    id: nextMedMa
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: if (root.currentPlayer && root.currentPlayer.canGoNext) root.currentPlayer.Next()
                                }
                            }
                        }
                    }
                }

                // 4. MATERIAL YOU THICK PILL SLIDERS (Volume 0–150% + Audio Mixer Chevron + Brightness)
                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 8

                    Rectangle {
                        visible: root.audioAvailable
                        Layout.fillWidth: true
                        Layout.preferredHeight: 38
                        radius: 19
                        color: root.surfaceTile

                        RowLayout {
                            anchors.fill: parent
                            anchors.leftMargin: 6
                            anchors.rightMargin: 6
                            spacing: 6

                            Rectangle {
                                width: 30
                                height: 30
                                radius: 15
                                color: muteMa.containsMouse ? root.surfaceHover : "transparent"

                                Kirigami.Icon {
                                    anchors.centerIn: parent
                                    width: 18
                                    height: 18
                                    source: root.volumeGlyph
                                    isMask: true
                                    color: root.audioMuted ? Kirigami.Theme.disabledTextColor : root.volumeActiveColor
                                }
                                QQC2.ToolTip.visible: muteMa.containsMouse
                                QQC2.ToolTip.text: root.audioMuted ? "Unmute" : "Mute"
                                QQC2.ToolTip.delay: 350

                                MouseArea {
                                    id: muteMa
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: root.toggleMute()
                                }
                            }

                            Item {
                                id: volTrackContainer
                                Layout.fillWidth: true
                                Layout.preferredHeight: 28

                                readonly property real volRatio: root.audioMuted ? 0 : Math.min(1.0, root.volumePct / root.maxVolumePct)

                                Rectangle {
                                    anchors.verticalCenter: parent.verticalCenter
                                    width: parent.width
                                    height: 12
                                    radius: 6
                                    color: root.isDark ? Qt.rgba(1, 1, 1, 0.14) : Qt.rgba(0, 0, 0, 0.12)

                                    Rectangle {
                                        visible: root.maxVolumePct > 100
                                        x: Math.round(parent.width * (100.0 / root.maxVolumePct))
                                        y: 2
                                        width: 2
                                        height: parent.height - 4
                                        radius: 1
                                        color: Kirigami.Theme.textColor
                                        opacity: 0.35
                                    }

                                    Rectangle {
                                        width: Math.max(height, Math.round(parent.width * volTrackContainer.volRatio))
                                        height: parent.height
                                        radius: 6
                                        color: root.audioMuted ? Kirigami.Theme.disabledTextColor : root.volumeActiveColor
                                    }
                                }

                                Rectangle {
                                    anchors.verticalCenter: parent.verticalCenter
                                    x: Math.max(0, Math.min(parent.width - width, Math.round(parent.width * volTrackContainer.volRatio - width / 2)))
                                    width: 18
                                    height: 18
                                    radius: 9
                                    color: "#ffffff"
                                    border.width: 2
                                    border.color: root.audioMuted ? Kirigami.Theme.disabledTextColor : root.volumeActiveColor
                                }

                                MouseArea {
                                    anchors.fill: parent
                                    cursorShape: Qt.PointingHandCursor
                                    function applyX(mx) {
                                        var ratio = Math.max(0, Math.min(1, mx / Math.max(1, width)));
                                        root.setVolumePercent(Math.round(ratio * root.maxVolumePct));
                                    }
                                    onPressed: function(mouse) { applyX(mouse.x); }
                                    onPositionChanged: function(mouse) { if (pressed) applyX(mouse.x); }
                                }
                            }

                            Text {
                                text: root.audioMuted ? "Muted" : (root.volumePct + "%")
                                font.pixelSize: 11
                                font.weight: root.audioBoosted ? Font.DemiBold : Font.Medium
                                color: root.audioBoosted ? root.volumeActiveColor : Kirigami.Theme.disabledTextColor
                                Layout.preferredWidth: 34
                                horizontalAlignment: Text.AlignRight
                            }

                            Rectangle {
                                id: boostPill
                                width: 38
                                height: 24
                                radius: 12
                                color: Plasmoid.configuration.raiseMaxVolume
                                       ? Qt.rgba(root.volumeActiveColor.r, root.volumeActiveColor.g, root.volumeActiveColor.b, root.isDark ? 0.25 : 0.18)
                                       : (boostMa.containsMouse ? root.surfaceHover : "transparent")
                                border.width: 1
                                border.color: Plasmoid.configuration.raiseMaxVolume ? root.volumeActiveColor : root.hairline

                                Text {
                                    anchors.centerIn: parent
                                    text: Plasmoid.configuration.raiseMaxVolume ? "150%" : "100%"
                                    font.pixelSize: 10
                                    font.weight: Font.DemiBold
                                    color: Plasmoid.configuration.raiseMaxVolume ? root.volumeActiveColor : Kirigami.Theme.disabledTextColor
                                }

                                QQC2.ToolTip.visible: boostMa.containsMouse
                                QQC2.ToolTip.text: Plasmoid.configuration.raiseMaxVolume
                                    ? "Over-amplification active (click to cap at 100%)"
                                    : "Click to allow 150% volume boost"
                                QQC2.ToolTip.delay: 300

                                MouseArea {
                                    id: boostMa
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: root.toggleRaiseMaxVolume()
                                }
                            }

                            // Drill-down chevron to Audio Output Switcher & Per-App Mixer!
                            Rectangle {
                                width: 26
                                height: 28
                                radius: 13
                                color: mixMa.containsMouse ? root.surfaceHover : "transparent"

                                Kirigami.Icon {
                                    anchors.centerIn: parent
                                    width: 14
                                    height: 14
                                    source: "go-next"
                                    isMask: true
                                    color: Kirigami.Theme.disabledTextColor
                                }

                                QQC2.ToolTip.visible: mixMa.containsMouse
                                QQC2.ToolTip.text: "Output devices & app mixer"
                                QQC2.ToolTip.delay: 300

                                MouseArea {
                                    id: mixMa
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: root.currentPage = "audio"
                                }
                            }
                        }
                    }

                    // Brightness Pill Slider (auto-shown when hardware/DDC brightness is supported)
                    Rectangle {
                        id: brightnessCard
                        visible: sbControl.isBrightnessAvailable && root.mainDisplay !== null
                        Layout.fillWidth: true
                        Layout.preferredHeight: 38
                        radius: 19
                        color: root.surfaceTile

                        readonly property int brightPct: (root.mainDisplay && root.mainDisplay.maxBrightness > 0)
                            ? Math.round(root.mainDisplay.brightness / root.mainDisplay.maxBrightness * 100)
                            : 100

                        RowLayout {
                            anchors.fill: parent
                            anchors.leftMargin: 12
                            anchors.rightMargin: 14
                            spacing: 10

                            Kirigami.Icon {
                                source: "brightness-high-symbolic"
                                Layout.preferredWidth: 18
                                Layout.preferredHeight: 18
                                isMask: true
                                color: root.accentColor
                            }

                            Item {
                                Layout.fillWidth: true
                                Layout.preferredHeight: 28

                                Rectangle {
                                    anchors.verticalCenter: parent.verticalCenter
                                    width: parent.width
                                    height: 12
                                    radius: 6
                                    color: root.isDark ? Qt.rgba(1, 1, 1, 0.14) : Qt.rgba(0, 0, 0, 0.12)

                                    Rectangle {
                                        width: Math.max(height, Math.round(parent.width * (brightnessCard.brightPct / 100.0)))
                                        height: parent.height
                                        radius: 6
                                        color: root.accentColor
                                    }
                                }

                                Rectangle {
                                    anchors.verticalCenter: parent.verticalCenter
                                    x: Math.max(0, Math.min(parent.width - width, Math.round(parent.width * (brightnessCard.brightPct / 100.0) - width / 2)))
                                    width: 18
                                    height: 18
                                    radius: 9
                                    color: "#ffffff"
                                    border.width: 2
                                    border.color: root.accentColor
                                }

                                MouseArea {
                                    anchors.fill: parent
                                    cursorShape: Qt.PointingHandCursor
                                    function applyB(mx) {
                                        if (!root.mainDisplay) return;
                                        var ratio = Math.max(0.05, Math.min(1, mx / Math.max(1, width)));
                                        var val = Math.round(ratio * root.mainDisplay.maxBrightness);
                                        sbControl.setBrightness(root.mainDisplay.displayName, val);
                                    }
                                    onPressed: function(mouse) { applyB(mouse.x); }
                                    onPositionChanged: function(mouse) { if (pressed) applyB(mouse.x); }
                                }
                            }

                            Text {
                                text: brightnessCard.brightPct + "%"
                                font.pixelSize: 11
                                font.weight: Font.Medium
                                color: Kirigami.Theme.disabledTextColor
                                Layout.preferredWidth: 36
                                horizontalAlignment: Text.AlignRight
                            }
                        }
                    }
                }

                // 5. MATERIAL YOU DYNAMIC ACCENT PALETTE + WALLPAPER AUTO-MATCH
                Rectangle {
                    visible: Plasmoid.configuration.showAccentPicker
                    Layout.fillWidth: true
                    Layout.preferredHeight: 38
                    radius: 19
                    color: root.surfaceTile

                    RowLayout {
                        anchors.fill: parent
                        anchors.leftMargin: 14
                        anchors.rightMargin: 10
                        spacing: 7

                        Text {
                            text: "Material You"
                            font.pixelSize: 12
                            font.weight: Font.Medium
                            color: Kirigami.Theme.disabledTextColor
                            Layout.fillWidth: true
                        }

                        // Wallpaper Auto-Accent Pill
                        Rectangle {
                            id: autoAccentPill
                            width: 44
                            height: 24
                            radius: 12
                            color: autoMa.containsMouse ? root.surfaceHover : "transparent"
                            border.width: 1
                            border.color: root.hairline

                            Text {
                                anchors.centerIn: parent
                                text: "Auto"
                                font.pixelSize: 10
                                font.weight: Font.DemiBold
                                color: root.accentColor
                            }
                            QQC2.ToolTip.visible: autoMa.containsMouse
                            QQC2.ToolTip.text: "Match Material You accent to active wallpaper"
                            QQC2.ToolTip.delay: 250

                            MouseArea {
                                id: autoMa
                                anchors.fill: parent
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor
                                onClicked: executable.exec("$HOME/.local/bin/gridos-theme-switch --accent auto")
                            }
                        }

                        Repeater {
                            model: [
                                { slug: "blue",     label: "Grid Blue",  swatch: root.isDark ? "#8ab4f8" : "#1a73e8" },
                                { slug: "sage",     label: "Sage Green",   swatch: root.isDark ? "#81c995" : "#1e8e3e" },
                                { slug: "lavender", label: "Lavender",     swatch: root.isDark ? "#c58af9" : "#7b4ce2" },
                                { slug: "coral",    label: "Coral Rose",   swatch: root.isDark ? "#f28b82" : "#d93025" },
                                { slug: "amber",    label: "Warm Amber",   swatch: root.isDark ? "#fdd663" : "#c26401" }
                            ]

                            delegate: Rectangle {
                                id: swatchDot
                                width: 22
                                height: 22
                                radius: 11
                                color: modelData.swatch
                                border.width: dotMa.containsMouse || (Math.abs(root.accentColor.r - Qt.color(modelData.swatch).r) < 0.08 && Math.abs(root.accentColor.g - Qt.color(modelData.swatch).g) < 0.08) ? 2 : 0
                                border.color: Kirigami.Theme.textColor
                                scale: dotMa.pressed ? 0.88 : (dotMa.containsMouse ? 1.12 : 1.0)
                                Behavior on scale { NumberAnimation { duration: 100 } }

                                QQC2.ToolTip.visible: dotMa.containsMouse
                                QQC2.ToolTip.text: modelData.label
                                QQC2.ToolTip.delay: 250

                                MouseArea {
                                    id: dotMa
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: {
                                        root.activeAccentSlug = modelData.slug;
                                        executable.exec("$HOME/.local/bin/gridos-theme-switch --accent " + modelData.slug);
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
}
