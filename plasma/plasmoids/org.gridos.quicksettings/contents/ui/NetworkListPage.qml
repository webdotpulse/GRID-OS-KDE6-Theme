import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.networkmanagement as PlasmaNM

// GRID OS Inline Wi-Fi & Network Connections Sub-Page
ColumnLayout {
    id: netPageRoot
    property bool isDark: true
    property color accentColor: Kirigami.Theme.highlightColor
    property color surfaceTile: Qt.rgba(1, 1, 1, 0.08)
    property color surfaceHover: Qt.rgba(1, 1, 1, 0.14)
    property var handler
    signal openNetworkSettings()

    spacing: 10

    PlasmaNM.NetworkModel { id: rawNetModel }
    PlasmaNM.AppletProxyModel {
        id: netProxyModel
        sourceModel: rawNetModel
    }

    ListView {
        Layout.fillWidth: true
        Layout.preferredHeight: 310
        clip: true
        spacing: 6
        model: netProxyModel

        delegate: Rectangle {
            id: connItem
            readonly property bool isConnected: model.ConnectionState === PlasmaNM.Enums.Activated
            readonly property bool isConnecting: model.ConnectionState === PlasmaNM.Enums.Activating

            width: ListView.view.width
            height: 48
            radius: 18
            color: connItem.isConnected
                   ? Qt.rgba(netPageRoot.accentColor.r, netPageRoot.accentColor.g, netPageRoot.accentColor.b, netPageRoot.isDark ? 0.24 : 0.16)
                   : (cma.containsMouse ? netPageRoot.surfaceHover : netPageRoot.surfaceTile)
            border.width: connItem.isConnected ? 1 : 0
            border.color: netPageRoot.accentColor

            RowLayout {
                anchors.fill: parent
                anchors.leftMargin: 12
                anchors.rightMargin: 12
                spacing: 10

                Kirigami.Icon {
                    source: model.ConnectionIcon || "network-wireless-signal-good-symbolic"
                    Layout.preferredWidth: 18
                    Layout.preferredHeight: 18
                    isMask: true
                    color: connItem.isConnected ? netPageRoot.accentColor : Kirigami.Theme.textColor
                }

                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 1
                    Text {
                        Layout.fillWidth: true
                        text: model.Name || "Network"
                        elide: Text.ElideRight
                        font.pixelSize: 12
                        font.weight: connItem.isConnected ? Font.DemiBold : Font.Medium
                        color: Kirigami.Theme.textColor
                    }
                    Text {
                        Layout.fillWidth: true
                        text: connItem.isConnected ? "Connected · click to disconnect"
                              : (connItem.isConnecting ? "Connecting..." : (model.Signal ? (model.Signal + "% signal") : "Available"))
                        elide: Text.ElideRight
                        font.pixelSize: 10
                        color: connItem.isConnected ? netPageRoot.accentColor : Kirigami.Theme.disabledTextColor
                    }
                }
            }

            MouseArea {
                id: cma
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: {
                    if (!netPageRoot.handler) return;
                    if (connItem.isConnected || connItem.isConnecting) {
                        netPageRoot.handler.deactivateConnection(model.ConnectionPath, model.DevicePath);
                    } else if (model.ConnectionPath && model.ConnectionPath !== "") {
                        netPageRoot.handler.activateConnection(model.ConnectionPath, model.DevicePath, model.SpecificPath);
                    } else {
                        netPageRoot.handler.addAndActivateConnection(model.DevicePath, model.SpecificPath);
                    }
                }
            }
        }

        Text {
            anchors.centerIn: parent
            visible: parent.count === 0
            text: "No networks found"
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
            color: scanMa.containsMouse ? netPageRoot.surfaceHover : netPageRoot.surfaceTile
            Text {
                anchors.centerIn: parent
                text: "Rescan"
                font.pixelSize: 12
                font.weight: Font.Medium
                color: Kirigami.Theme.textColor
            }
            MouseArea {
                id: scanMa
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: if (netPageRoot.handler) netPageRoot.handler.requestScan()
            }
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 34
            radius: 17
            color: nkcmMa.containsMouse ? netPageRoot.surfaceHover : netPageRoot.surfaceTile
            Text {
                anchors.centerIn: parent
                text: "Network Settings"
                font.pixelSize: 12
                font.weight: Font.Medium
                color: netPageRoot.accentColor
            }
            MouseArea {
                id: nkcmMa
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: netPageRoot.openNetworkSettings()
            }
        }
    }
}
