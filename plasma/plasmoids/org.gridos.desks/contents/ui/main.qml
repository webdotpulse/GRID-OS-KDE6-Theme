import QtQuick
import QtQuick.Layouts

import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as Plasma5Support
import org.kde.taskmanager as TaskManager
import org.kde.kirigami as Kirigami

PlasmoidItem {
    id: root

    readonly property bool isDark: Kirigami.Theme.backgroundColor.hslLightness < 0.5
    readonly property color accentColor: Kirigami.Theme.highlightColor
    readonly property color accentTextColor: accentColor.hslLightness > 0.58 ? "#202124" : "#ffffff"
    readonly property color surfaceTile: isDark ? Qt.rgba(1, 1, 1, 0.08) : Qt.rgba(0, 0, 0, 0.06)
    readonly property color surfaceHover: isDark ? Qt.rgba(1, 1, 1, 0.15) : Qt.rgba(0, 0, 0, 0.10)
    readonly property color hairline: isDark ? Qt.rgba(1, 1, 1, 0.12) : Qt.rgba(0, 0, 0, 0.10)

    readonly property bool desksEnabled: Plasmoid.configuration.enabled !== false
    readonly property bool isVisibleOnShelf: desksEnabled && (!Plasmoid.configuration.autoHideSingleDesk || vdInfo.numberOfDesktops > 1)
    readonly property int maxDesksLimit: Math.max(2, Plasmoid.configuration.maxDesks || 6)
    readonly property int labelStyle: Plasmoid.configuration.labelStyle || 0

    preferredRepresentation: fullRepresentation
    Plasmoid.title: "GRID OS Desks"
    Plasmoid.icon: "preferences-desktop-virtual"
    Plasmoid.status: isVisibleOnShelf ? PlasmaCore.Types.ActiveStatus : PlasmaCore.Types.HiddenStatus
    toolTipMainText: "GRID OS Desks"
    toolTipSubText: "Scroll to switch · Click active Desk for Overview · + to add Desk · × to close extra Desks"

    TaskManager.VirtualDesktopInfo { id: vdInfo }

    Plasma5Support.DataSource {
        id: dbusExec
        engine: "executable"
        connectedSources: []
        onNewData: function(sourceName) { disconnectSource(sourceName); }
        function exec(cmd) { connectSource(cmd); }
    }

    readonly property int currentIndex: {
        var ids = vdInfo.desktopIds || [];
        for (var i = 0; i < ids.length; ++i) {
            if (ids[i] === vdInfo.currentDesktop) return i;
        }
        return 0;
    }

    function deskLabel(idx, isActive) {
        if (labelStyle === 1) {
            return "" + (idx + 1);
        }
        if (labelStyle === 2) {
            var names = vdInfo.desktopNames || [];
            if (idx < names.length && names[idx] && String(names[idx]).length > 0) {
                return String(names[idx]);
            }
        }
        return vdInfo.numberOfDesktops <= 2
               ? ("Desk " + (idx + 1))
               : (isActive ? ("Desk " + (idx + 1)) : ("" + (idx + 1)));
    }

    function switchToDesktop(zeroIdx) {
        var ids = vdInfo.desktopIds || [];
        if (zeroIdx < 0 || zeroIdx >= ids.length) return;
        dbusExec.exec("qdbus6 org.kde.KWin /KWin setCurrentDesktop " + (zeroIdx + 1));
    }

    function addDesk() {
        var nextPos = vdInfo.numberOfDesktops;
        var label = "Desk " + (nextPos + 1);
        dbusExec.exec("qdbus6 org.kde.KWin /VirtualDesktopManager createDesktop " + nextPos + " '" + label + "'");
    }

    function removeDesk(zeroIdx) {
        var ids = vdInfo.desktopIds || [];
        if (ids.length <= 1 || zeroIdx < 0 || zeroIdx >= ids.length) return;
        var uid = String(ids[zeroIdx]).replace(/'/g, "");
        dbusExec.exec("qdbus6 org.kde.KWin /VirtualDesktopManager removeDesktop '" + uid + "'");
    }

    function openOverview() {
        dbusExec.exec("qdbus6 org.kde.kglobalaccel /component/kwin invokeShortcut Overview");
    }

    fullRepresentation: Item {
        visible: root.isVisibleOnShelf
        Layout.minimumWidth: root.isVisibleOnShelf ? deskPill.implicitWidth + 6 : 0
        Layout.preferredWidth: root.isVisibleOnShelf ? deskPill.implicitWidth + 6 : 0
        Layout.maximumWidth: root.isVisibleOnShelf ? deskPill.implicitWidth + 6 : 0
        Layout.minimumHeight: root.isVisibleOnShelf ? 34 : 0
        Layout.preferredHeight: root.isVisibleOnShelf ? 36 : 0

        Rectangle {
            id: deskPill
            visible: root.isVisibleOnShelf
            anchors.centerIn: parent
            implicitWidth: deskRow.implicitWidth + 10
            width: implicitWidth
            height: 34
            radius: 17
            color: root.surfaceTile
            border.width: 1
            border.color: root.hairline

            RowLayout {
                id: deskRow
                anchors.centerIn: parent
                spacing: 4

                Repeater {
                    model: vdInfo.numberOfDesktops
                    delegate: Rectangle {
                        id: dChip
                        readonly property bool isActive: index === root.currentIndex
                        readonly property bool showClose: vdInfo.numberOfDesktops > 1 && (dMa.containsMouse || closeMa.containsMouse)

                        Layout.preferredHeight: 26
                        Layout.preferredWidth: chipInner.implicitWidth + 16
                        radius: 13
                        color: dChip.isActive
                               ? root.accentColor
                               : (dMa.containsMouse || closeMa.containsMouse ? root.surfaceHover : "transparent")
                        Behavior on color { ColorAnimation { duration: 120 } }

                        RowLayout {
                            id: chipInner
                            anchors.centerIn: parent
                            spacing: 4

                            Text {
                                text: root.deskLabel(index, dChip.isActive)
                                font.pixelSize: 11
                                font.weight: dChip.isActive ? Font.DemiBold : Font.Medium
                                color: dChip.isActive ? root.accentTextColor : Kirigami.Theme.textColor
                            }

                            // Hover "×" to close extra Desks right from the Shelf
                            Rectangle {
                                visible: dChip.showClose
                                Layout.preferredWidth: 16
                                Layout.preferredHeight: 16
                                radius: 8
                                z: 2
                                color: closeMa.containsMouse
                                       ? (dChip.isActive ? Qt.rgba(0, 0, 0, 0.22) : root.surfaceHover)
                                       : "transparent"

                                Kirigami.Icon {
                                    anchors.centerIn: parent
                                    width: 10
                                    height: 10
                                    source: "window-close"
                                    isMask: true
                                    color: dChip.isActive ? root.accentTextColor : Kirigami.Theme.textColor
                                }

                                MouseArea {
                                    id: closeMa
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: root.removeDesk(index)
                                }
                            }
                        }

                        MouseArea {
                            id: dMa
                            anchors.fill: parent
                            hoverEnabled: true
                            acceptedButtons: Qt.LeftButton | Qt.MiddleButton
                            cursorShape: Qt.PointingHandCursor
                            onClicked: function(mouse) {
                                if (mouse.button === Qt.MiddleButton && vdInfo.numberOfDesktops > 1) {
                                    root.removeDesk(index);
                                } else if (dChip.isActive) {
                                    root.openOverview();
                                } else {
                                    root.switchToDesktop(index);
                                }
                            }
                        }
                    }
                }

                Rectangle {
                    visible: Plasmoid.configuration.showAddButton !== false && vdInfo.numberOfDesktops < root.maxDesksLimit
                    Layout.preferredWidth: 24
                    Layout.preferredHeight: 24
                    radius: 12
                    color: addMa.containsMouse ? root.surfaceHover : "transparent"

                    Kirigami.Icon {
                        anchors.centerIn: parent
                        width: 13
                        height: 13
                        source: "list-add"
                        isMask: true
                        color: Kirigami.Theme.disabledTextColor
                    }

                    MouseArea {
                        id: addMa
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: root.addDesk()
                    }
                }
            }
        }

        WheelHandler {
            enabled: root.isVisibleOnShelf
            onWheel: function(event) {
                if (vdInfo.numberOfDesktops <= 1) return;
                var delta = event.angleDelta.y > 0 ? -1 : 1;
                var nextIdx = Math.max(0, Math.min(vdInfo.numberOfDesktops - 1, root.currentIndex + delta));
                if (nextIdx !== root.currentIndex) {
                    root.switchToDesktop(nextIdx);
                }
            }
        }
    }
}
