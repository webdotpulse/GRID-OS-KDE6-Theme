import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.notificationmanager as NotificationManager

// GRID OS Material You Notification Center Sub-Page (DND Switch + Live Notification Cards + Actions + Clear All)
ColumnLayout {
    id: notifPageRoot
    property bool isDark: true
    property color accentColor: Kirigami.Theme.highlightColor
    property color surfaceTile: Qt.rgba(1, 1, 1, 0.08)
    property color surfaceHover: Qt.rgba(1, 1, 1, 0.14)
    property color hairline: Qt.rgba(1, 1, 1, 0.12)
    property var notifModel: null
    property bool dndActive: false
    signal toggleDnd()
    signal openNotificationSettings()

    readonly property color accentTextColor: accentColor.hslLightness > 0.58 ? "#202124" : "#ffffff"

    function plainText(raw) {
        if (!raw) return "";
        return String(raw)
            .replace(/<br\s*\/?>/gi, " ")
            .replace(/<[^>]+>/g, "")
            .replace(/&amp;/g, "&")
            .replace(/&lt;/g, "<")
            .replace(/&gt;/g, ">")
            .replace(/&quot;/g, "\"")
            .replace(/&#39;/g, "'")
            .replace(/\s+/g, " ")
            .trim();
    }

    spacing: 10

    // Material 3 Do Not Disturb Switch Pill at top of Notification Center
    Rectangle {
        Layout.fillWidth: true
        Layout.preferredHeight: 48
        radius: 18
        color: dndCardMa.containsMouse ? notifPageRoot.surfaceHover : notifPageRoot.surfaceTile
        border.width: 1
        border.color: notifPageRoot.dndActive ? notifPageRoot.accentColor : notifPageRoot.hairline
        Behavior on color { ColorAnimation { duration: 120 } }

        RowLayout {
            anchors.fill: parent
            anchors.leftMargin: 12
            anchors.rightMargin: 12
            spacing: 10

            Kirigami.Icon {
                source: notifPageRoot.dndActive ? "notifications-disabled" : "notifications"
                Layout.preferredWidth: 18
                Layout.preferredHeight: 18
                isMask: true
                color: notifPageRoot.dndActive ? notifPageRoot.accentColor : Kirigami.Theme.textColor
            }

            ColumnLayout {
                Layout.fillWidth: true
                spacing: 0
                Text {
                    text: "Do Not Disturb"
                    font.pixelSize: 12
                    font.weight: Font.DemiBold
                    color: Kirigami.Theme.textColor
                }
                Text {
                    text: notifPageRoot.dndActive ? "Incoming popups are silenced" : "Showing incoming notifications"
                    font.pixelSize: 10
                    color: Kirigami.Theme.disabledTextColor
                }
            }

            // Material 3 Pill Switch
            Rectangle {
                Layout.preferredWidth: 40
                Layout.preferredHeight: 22
                radius: 11
                color: notifPageRoot.dndActive
                       ? notifPageRoot.accentColor
                       : (notifPageRoot.isDark ? Qt.rgba(1, 1, 1, 0.16) : Qt.rgba(0, 0, 0, 0.16))
                Behavior on color { ColorAnimation { duration: 140 } }

                Rectangle {
                    width: 16
                    height: 16
                    radius: 8
                    anchors.verticalCenter: parent.verticalCenter
                    x: notifPageRoot.dndActive ? parent.width - width - 3 : 3
                    color: notifPageRoot.dndActive ? notifPageRoot.accentTextColor : "#ffffff"
                    Behavior on x { NumberAnimation { duration: 140; easing.type: Easing.OutCubic } }
                }
            }
        }

        MouseArea {
            id: dndCardMa
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: notifPageRoot.toggleDnd()
        }
    }

    ListView {
        id: notifListView
        Layout.fillWidth: true
        Layout.preferredHeight: 280
        clip: true
        spacing: 8
        model: notifPageRoot.notifModel

        delegate: Rectangle {
            id: nCard
            width: ListView.view.width
            implicitHeight: nCol.implicitHeight + 22
            height: implicitHeight
            radius: 16
            color: nMa.containsMouse ? notifPageRoot.surfaceHover : notifPageRoot.surfaceTile
            border.width: 1
            border.color: notifPageRoot.hairline
            Behavior on color { ColorAnimation { duration: 110 } }

            readonly property int rowIdx: index
            readonly property var actNames: model.actionNames || []
            readonly property var actLabels: model.actionLabels || []

            ColumnLayout {
                id: nCol
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.top: parent.top
                anchors.margins: 11
                spacing: 4

                RowLayout {
                    Layout.fillWidth: true
                    spacing: 8

                    Kirigami.Icon {
                        source: model.applicationIconName || model.iconName || model.decoration || "notifications"
                        Layout.preferredWidth: 16
                        Layout.preferredHeight: 16
                    }

                    Text {
                        Layout.fillWidth: true
                        text: model.applicationName || "Notification"
                        textFormat: Text.PlainText
                        elide: Text.ElideRight
                        font.pixelSize: 11
                        font.weight: Font.DemiBold
                        color: notifPageRoot.accentColor
                    }

                    Text {
                        visible: model.created !== undefined && model.created !== null
                        text: model.created ? Qt.formatTime(model.created, "HH:mm") : ""
                        font.pixelSize: 10
                        color: Kirigami.Theme.disabledTextColor
                    }

                    Rectangle {
                        Layout.preferredWidth: 24
                        Layout.preferredHeight: 24
                        radius: 12
                        z: 2
                        color: dismissMa.containsMouse ? notifPageRoot.surfaceHover : "transparent"

                        Kirigami.Icon {
                            anchors.centerIn: parent
                            width: 12
                            height: 12
                            source: "window-close"
                            isMask: true
                            color: Kirigami.Theme.disabledTextColor
                        }

                        MouseArea {
                            id: dismissMa
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                if (notifPageRoot.notifModel) {
                                    notifPageRoot.notifModel.close(notifPageRoot.notifModel.index(nCard.rowIdx, 0));
                                }
                            }
                        }
                    }
                }

                Text {
                    Layout.fillWidth: true
                    visible: text.length > 0
                    text: notifPageRoot.plainText(model.summary || model.display)
                    textFormat: Text.PlainText
                    wrapMode: Text.Wrap
                    maximumLineCount: 2
                    elide: Text.ElideRight
                    font.pixelSize: 12
                    font.weight: Font.DemiBold
                    color: Kirigami.Theme.textColor
                }

                Text {
                    Layout.fillWidth: true
                    visible: text.length > 0
                    text: notifPageRoot.plainText(model.body)
                    textFormat: Text.PlainText
                    wrapMode: Text.Wrap
                    maximumLineCount: 4
                    elide: Text.ElideRight
                    font.pixelSize: 11
                    color: Kirigami.Theme.disabledTextColor
                }

                // Optional Notification Action Pills (e.g. Open, View, Reply)
                Flow {
                    Layout.fillWidth: true
                    Layout.topMargin: 4
                    spacing: 6
                    visible: nCard.actNames.length > 0

                    Repeater {
                        model: nCard.actNames.length
                        delegate: Rectangle {
                            height: 24
                            width: actTxt.implicitWidth + 16
                            radius: 12
                            z: 2
                            color: actMa.containsMouse
                                   ? Qt.rgba(notifPageRoot.accentColor.r, notifPageRoot.accentColor.g, notifPageRoot.accentColor.b, notifPageRoot.isDark ? 0.30 : 0.22)
                                   : Qt.rgba(notifPageRoot.accentColor.r, notifPageRoot.accentColor.g, notifPageRoot.accentColor.b, notifPageRoot.isDark ? 0.18 : 0.12)
                            Text {
                                id: actTxt
                                anchors.centerIn: parent
                                text: (nCard.actLabels && nCard.actLabels[index]) ? nCard.actLabels[index] : nCard.actNames[index]
                                textFormat: Text.PlainText
                                font.pixelSize: 10
                                font.weight: Font.DemiBold
                                color: notifPageRoot.accentColor
                            }
                            MouseArea {
                                id: actMa
                                anchors.fill: parent
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor
                                onClicked: {
                                    if (notifPageRoot.notifModel) {
                                        var idx = notifPageRoot.notifModel.index(nCard.rowIdx, 0);
                                        notifPageRoot.notifModel.invokeAction(idx, nCard.actNames[index], NotificationManager.Notifications.Close);
                                    }
                                }
                            }
                        }
                    }
                }
            }

            MouseArea {
                id: nMa
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: {
                    if (notifPageRoot.notifModel) {
                        var idx = notifPageRoot.notifModel.index(nCard.rowIdx, 0);
                        if (model.hasDefaultAction) {
                            notifPageRoot.notifModel.invokeDefaultAction(idx, NotificationManager.Notifications.Close);
                        }
                    }
                }
            }
        }

        ColumnLayout {
            anchors.centerIn: parent
            visible: notifListView.count === 0
            spacing: 8
            Kirigami.Icon {
                Layout.alignment: Qt.AlignHCenter
                source: notifPageRoot.dndActive ? "notifications-disabled" : "notifications"
                Layout.preferredWidth: 32
                Layout.preferredHeight: 32
                isMask: true
                color: Kirigami.Theme.disabledTextColor
                opacity: 0.65
            }
            Text {
                Layout.alignment: Qt.AlignHCenter
                text: notifPageRoot.dndActive ? "Do Not Disturb is on" : "All caught up — no notifications"
                font.pixelSize: 12
                color: Kirigami.Theme.disabledTextColor
            }
        }
    }

    RowLayout {
        Layout.fillWidth: true
        spacing: 8

        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 34
            radius: 17
            color: clearMa.containsMouse ? notifPageRoot.surfaceHover : notifPageRoot.surfaceTile
            opacity: notifListView.count > 0 ? 1.0 : 0.45
            Text {
                anchors.centerIn: parent
                text: "Clear all"
                font.pixelSize: 12
                font.weight: Font.Medium
                color: Kirigami.Theme.textColor
            }
            MouseArea {
                id: clearMa
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: {
                    if (!notifPageRoot.notifModel) return;
                    notifPageRoot.notifModel.clear(NotificationManager.Notifications.ClearExpired);
                    var guard = 0;
                    while (notifPageRoot.notifModel.count > 0 && guard < 100) {
                        var before = notifPageRoot.notifModel.count;
                        notifPageRoot.notifModel.close(notifPageRoot.notifModel.index(0, 0));
                        if (notifPageRoot.notifModel.count >= before) break;
                        guard++;
                    }
                }
            }
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 34
            radius: 17
            color: nsetMa.containsMouse ? notifPageRoot.surfaceHover : notifPageRoot.surfaceTile
            Text {
                anchors.centerIn: parent
                text: "Notification Settings"
                font.pixelSize: 12
                font.weight: Font.Medium
                color: notifPageRoot.accentColor
            }
            MouseArea {
                id: nsetMa
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: notifPageRoot.openNotificationSettings()
            }
        }
    }
}
