import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.bluezqt as BluezQt

// GRID OS Inline Bluetooth Device List Sub-Page
ColumnLayout {
    id: btPageRoot
    property bool isDark: true
    property color accentColor: Kirigami.Theme.highlightColor
    property color surfaceTile: Qt.rgba(1, 1, 1, 0.08)
    property color surfaceHover: Qt.rgba(1, 1, 1, 0.14)
    signal openBluetoothSettings()
    signal pairNewDevice()

    spacing: 10

    BluezQt.DevicesModel { id: btDevicesModel }

    ListView {
        Layout.fillWidth: true
        Layout.preferredHeight: 310
        clip: true
        spacing: 6
        model: btDevicesModel

        delegate: Rectangle {
            id: btRow
            readonly property var dev: model.Device
            readonly property bool isConn: dev ? Boolean(dev.connected) : false

            width: ListView.view.width
            height: 48
            radius: 18
            color: btRow.isConn
                   ? Qt.rgba(btPageRoot.accentColor.r, btPageRoot.accentColor.g, btPageRoot.accentColor.b, btPageRoot.isDark ? 0.24 : 0.16)
                   : (bma.containsMouse ? btPageRoot.surfaceHover : btPageRoot.surfaceTile)
            border.width: btRow.isConn ? 1 : 0
            border.color: btPageRoot.accentColor

            RowLayout {
                anchors.fill: parent
                anchors.leftMargin: 12
                anchors.rightMargin: 12
                spacing: 10

                Kirigami.Icon {
                    source: (dev && dev.icon) ? dev.icon : "network-bluetooth-symbolic"
                    Layout.preferredWidth: 18
                    Layout.preferredHeight: 18
                    isMask: source.toString().indexOf("-symbolic") !== -1
                    color: btRow.isConn ? btPageRoot.accentColor : Kirigami.Theme.textColor
                }

                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 1
                    Text {
                        Layout.fillWidth: true
                        text: (dev && dev.name) ? dev.name : (model.Name || "Bluetooth Device")
                        elide: Text.ElideRight
                        font.pixelSize: 12
                        font.weight: btRow.isConn ? Font.DemiBold : Font.Medium
                        color: Kirigami.Theme.textColor
                    }
                    Text {
                        Layout.fillWidth: true
                        text: btRow.isConn ? "Connected · click to disconnect" : "Paired · click to connect"
                        elide: Text.ElideRight
                        font.pixelSize: 10
                        color: btRow.isConn ? btPageRoot.accentColor : Kirigami.Theme.disabledTextColor
                    }
                }
            }

            MouseArea {
                id: bma
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: {
                    if (!btRow.dev) return;
                    if (btRow.isConn) {
                        btRow.dev.disconnectFromDevice();
                    } else {
                        btRow.dev.connectToDevice();
                    }
                }
            }
        }

        Text {
            anchors.centerIn: parent
            visible: parent.count === 0
            text: BluezQt.Manager.adapters.length === 0 ? "No Bluetooth adapter found" : "No paired Bluetooth devices"
            font.pixelSize: 12
            color: Kirigami.Theme.disabledTextColor
        }
    }

    RowLayout {
        Layout.fillWidth: true
        spacing: 8

        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 34
            radius: 17
            color: pairMa.containsMouse ? btPageRoot.surfaceHover : btPageRoot.surfaceTile
            Text {
                anchors.centerIn: parent
                text: "+ Pair Device"
                font.pixelSize: 12
                font.weight: Font.Medium
                color: Kirigami.Theme.textColor
            }
            MouseArea {
                id: pairMa
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: btPageRoot.pairNewDevice()
            }
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 34
            radius: 17
            color: bkcmMa.containsMouse ? btPageRoot.surfaceHover : btPageRoot.surfaceTile
            Text {
                anchors.centerIn: parent
                text: "Bluetooth Settings"
                font.pixelSize: 12
                font.weight: Font.Medium
                color: btPageRoot.accentColor
            }
            MouseArea {
                id: bkcmMa
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: btPageRoot.openBluetoothSettings()
            }
        }
    }
}
