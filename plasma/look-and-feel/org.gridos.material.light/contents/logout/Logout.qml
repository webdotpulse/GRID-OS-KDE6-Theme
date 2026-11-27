import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2

import org.kde.coreaddons as KCoreAddons
import org.kde.kirigami as Kirigami
import org.kde.plasma.private.sessions

import "timer.js" as AutoTriggerTimer

Item {
    id: root
    Kirigami.Theme.inherit: false
    Kirigami.Theme.colorSet: Kirigami.Theme.Complementary
    height: screenGeometry.height
    width: screenGeometry.width

    signal logoutRequested()
    signal haltRequested()
    signal haltUpdateRequested()
    signal suspendRequested(int spdMethod)
    signal rebootRequested()
    signal rebootRequested2(int opt)
    signal rebootUpdateRequested()
    signal cancelRequested()
    signal lockScreenRequested()
    signal cancelSoftwareUpdateRequested()

    function sleepRequested() { root.suspendRequested(2); }
    function hibernateRequested() { root.suspendRequested(4); }

    property real timeout: 30
    property real remainingTime: root.timeout
    readonly property bool showAllOptions: sdtype === ShutdownType.ShutdownTypeDefault

    // Adaptive Material You colors (Dark Frosted GRID OS surface)
    readonly property color accentColor: Kirigami.Theme.highlightColor
    readonly property color cardBg: Qt.rgba(255/255, 255/255, 255/255, 0.94)
    readonly property color cardBorder: Qt.rgba(0, 0, 0, 0.10)
    readonly property color pillBg: Qt.rgba(0, 0, 0, 0.055)
    readonly property color pillHover: Qt.rgba(0, 0, 0, 0.10)
    readonly property color fgPrimary: "#202124"
    readonly property color fgSecondary: "#5f6368"

    property var currentAction: {
        switch (sdtype) {
        case ShutdownType.ShutdownTypeReboot:
            return () => softwareUpdatePending ? rebootUpdateRequested() : rebootRequested();
        case ShutdownType.ShutdownTypeHalt:
            return () => softwareUpdatePending ? haltUpdateRequested() : haltRequested();
        default:
            return () => logoutRequested();
        }
    }

    KCoreAddons.KUser { id: kuser }

    SessionsModel {
        id: otherSessionsModel
        includeUnusedSessions: false
        includeOwnSession: false
    }

    QQC2.Action {
        onTriggered: root.cancelRequested()
        shortcut: "Escape"
    }

    onRemainingTimeChanged: {
        if (remainingTime <= 0) {
            (currentAction)();
        }
    }

    Timer {
        id: countDownTimer
        running: !showAllOptions
        repeat: true
        interval: 1000
        onTriggered: remainingTime--
        Component.onCompleted: {
            AutoTriggerTimer.addCancelAutoTriggerCallback(function() {
                countDownTimer.running = false;
            });
        }
    }

    // Dimmed GRID OS scrim backdrop
    Rectangle {
        anchors.fill: parent
        color: "#000000"
        opacity: 0.62
    }

    MouseArea {
        anchors.fill: parent
        onClicked: root.cancelRequested()
    }

    // GRID OS Material You Action Pill Button
    component GridActionBtn: Item {
        id: actionBtn
        property string iconName: ""
        property string label: ""
        property bool primary: false
        signal triggered()

        Layout.preferredWidth: 104
        Layout.preferredHeight: 104
        implicitWidth: 104
        implicitHeight: 104
        focus: false
        activeFocusOnTab: true

        Keys.onReturnPressed: { AutoTriggerTimer.cancelAutoTrigger(); actionBtn.triggered(); }
        Keys.onEnterPressed: { AutoTriggerTimer.cancelAutoTrigger(); actionBtn.triggered(); }
        Keys.onSpacePressed: { AutoTriggerTimer.cancelAutoTrigger(); actionBtn.triggered(); }
        Keys.onPressed: { AutoTriggerTimer.cancelAutoTrigger(); }

        ColumnLayout {
            anchors.centerIn: parent
            spacing: 10

            Rectangle {
                Layout.alignment: Qt.AlignHCenter
                Layout.preferredWidth: 64
                Layout.preferredHeight: 64
                radius: 32
                color: actionBtn.primary
                       ? (ama.containsMouse || actionBtn.activeFocus ? Qt.lighter(root.accentColor, 1.08) : root.accentColor)
                       : (ama.containsMouse || actionBtn.activeFocus ? root.pillHover : root.pillBg)
                border.width: actionBtn.activeFocus ? 2 : 1
                border.color: actionBtn.activeFocus ? "#ffffff" : root.cardBorder
                scale: ama.pressed ? 0.92 : (ama.containsMouse ? 1.05 : 1.0)
                Behavior on scale { NumberAnimation { duration: 120; easing.type: Easing.OutCubic } }
                Behavior on color { ColorAnimation { duration: 130 } }

                Kirigami.Icon {
                    anchors.centerIn: parent
                    width: 28
                    height: 28
                    source: actionBtn.iconName
                    isMask: true
                    color: actionBtn.primary ? "#ffffff" : root.fgPrimary
                }
            }

            Text {
                Layout.alignment: Qt.AlignHCenter
                Layout.maximumWidth: 98
                text: actionBtn.label
                horizontalAlignment: Text.AlignHCenter
                elide: Text.ElideRight
                font.pixelSize: 13
                font.weight: actionBtn.primary || actionBtn.activeFocus ? Font.DemiBold : Font.Medium
                color: root.fgPrimary
            }
        }

        MouseArea {
            id: ama
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: {
                AutoTriggerTimer.cancelAutoTrigger();
                actionBtn.triggered();
            }
        }
    }

    // Centered Frosted GRID OS Modal Card
    Rectangle {
        id: modalCard
        anchors.centerIn: parent
        width: Math.max(420, cardCol.implicitWidth + 64)
        height: cardCol.implicitHeight + 56
        radius: 28
        color: root.cardBg
        border.width: 1
        border.color: root.cardBorder

        // Prevent clicks inside card from cancelling
        MouseArea { anchors.fill: parent }

        ColumnLayout {
            id: cardCol
            anchors.centerIn: parent
            spacing: 20

            // User avatar circle + full name
            ColumnLayout {
                Layout.alignment: Qt.AlignHCenter
                spacing: 10

                Rectangle {
                    Layout.alignment: Qt.AlignHCenter
                    Layout.preferredWidth: 72
                    Layout.preferredHeight: 72
                    radius: 36
                    color: root.pillBg
                    border.width: 2
                    border.color: root.accentColor
                    clip: true

                    Kirigami.Icon {
                        anchors.centerIn: parent
                        width: 44
                        height: 44
                        source: kuser.faceIconUrl.toString().length > 0 ? kuser.faceIconUrl : "user-identity"
                    }
                }

                Text {
                    Layout.alignment: Qt.AlignHCenter
                    text: kuser.fullName || kuser.loginName || "GRID OS"
                    font.pixelSize: 20
                    font.weight: Font.DemiBold
                    color: root.fgPrimary
                }

                Text {
                    Layout.alignment: Qt.AlignHCenter
                    visible: countDownTimer.running
                    text: {
                        switch (sdtype) {
                        case ShutdownType.ShutdownTypeReboot:
                            return "Restarting in " + root.remainingTime + "s";
                        case ShutdownType.ShutdownTypeNone:
                            return "Signing out in " + root.remainingTime + "s";
                        default:
                            return "Shutting down in " + root.remainingTime + "s";
                        }
                    }
                    font.pixelSize: 13
                    color: root.accentColor
                }

                Text {
                    Layout.alignment: Qt.AlignHCenter
                    visible: otherSessionsModel.count > 0 && (sdtype !== ShutdownType.ShutdownTypeNone || root.showAllOptions)
                    text: otherSessionsModel.count + " other user session active"
                    font.pixelSize: 12
                    color: "#fdd663"
                }
            }

            // Action Buttons Row
            RowLayout {
                id: btnRow
                Layout.alignment: Qt.AlignHCenter
                spacing: 12

                GridActionBtn {
                    iconName: "system-suspend"
                    label: "Sleep"
                    visible: spdMethods.SuspendState && root.showAllOptions
                    onTriggered: root.sleepRequested()
                }
                GridActionBtn {
                    iconName: "system-suspend-hibernate"
                    label: "Hibernate"
                    visible: spdMethods.HibernateState && root.showAllOptions
                    onTriggered: root.hibernateRequested()
                }
                GridActionBtn {
                    iconName: softwareUpdatePending ? "system-reboot-update" : "system-reboot"
                    label: softwareUpdatePending ? "Update & Restart" : "Restart"
                    primary: sdtype === ShutdownType.ShutdownTypeReboot
                    focus: sdtype === ShutdownType.ShutdownTypeReboot
                    visible: maysd && (sdtype === ShutdownType.ShutdownTypeReboot || root.showAllOptions)
                    onTriggered: softwareUpdatePending ? root.rebootUpdateRequested() : root.rebootRequested()
                }
                GridActionBtn {
                    iconName: softwareUpdatePending ? "system-shutdown-update" : "system-shutdown"
                    label: softwareUpdatePending ? "Update & Power Off" : "Power off"
                    primary: sdtype === ShutdownType.ShutdownTypeHalt || root.showAllOptions
                    focus: sdtype === ShutdownType.ShutdownTypeHalt || root.showAllOptions
                    visible: maysd && (sdtype === ShutdownType.ShutdownTypeHalt || root.showAllOptions)
                    onTriggered: softwareUpdatePending ? root.haltUpdateRequested() : root.haltRequested()
                }
                GridActionBtn {
                    iconName: "system-log-out"
                    label: "Sign out"
                    primary: sdtype === ShutdownType.ShutdownTypeNone
                    focus: sdtype === ShutdownType.ShutdownTypeNone
                    visible: canLogout && (sdtype === ShutdownType.ShutdownTypeNone || root.showAllOptions)
                    onTriggered: root.logoutRequested()
                }
            }

            // GRID OS Pill Cancel Button
            Rectangle {
                Layout.alignment: Qt.AlignHCenter
                Layout.topMargin: 4
                Layout.preferredWidth: 132
                Layout.preferredHeight: 38
                radius: 19
                color: cancelMa.containsMouse ? root.pillHover : root.pillBg
                border.width: 1
                border.color: root.cardBorder

                Text {
                    anchors.centerIn: parent
                    text: "Cancel"
                    font.pixelSize: 13
                    font.weight: Font.Medium
                    color: root.fgPrimary
                }

                MouseArea {
                    id: cancelMa
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: root.cancelRequested()
                }
            }
        }
    }
}
