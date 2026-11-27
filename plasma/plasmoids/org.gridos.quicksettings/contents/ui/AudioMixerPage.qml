import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import org.kde.plasma.private.volume as Vol

// GRID OS Audio Output Switcher & Per-Application Volume Mixer Sub-Page
ColumnLayout {
    id: mixerRoot
    property bool isDark: true
    property color accentColor: Kirigami.Theme.highlightColor
    property color accentTextColor: "#202124"
    property color surfaceTile: Qt.rgba(1, 1, 1, 0.08)
    property color surfaceHover: Qt.rgba(1, 1, 1, 0.14)
    property color hairline: Qt.rgba(1, 1, 1, 0.12)
    property int maxVolumePct: 150
    signal openAudioSettings()

    spacing: 10

    Vol.SinkModel { id: sinkModel }
    Vol.PulseObjectFilterModel {
        id: activeSinks
        filterOutInactiveDevices: true
        filterVirtualDevices: false
        sourceModel: sinkModel
    }

    Vol.SinkInputModel { id: sinkInputModel }
    Vol.PulseObjectFilterModel {
        id: activeApps
        filters: [{ role: "VirtualStream", value: false }]
        sourceModel: sinkInputModel
    }

    Flickable {
        Layout.fillWidth: true
        Layout.preferredHeight: 330
        contentHeight: mixerCol.implicitHeight
        clip: true

        ColumnLayout {
            id: mixerCol
            width: parent.width
            spacing: 12

            // Section 1: Output Devices
            Text {
                text: "Output devices"
                font.pixelSize: 11
                font.weight: Font.DemiBold
                color: Kirigami.Theme.disabledTextColor
            }

            ColumnLayout {
                Layout.fillWidth: true
                spacing: 6

                Repeater {
                    model: activeSinks
                    delegate: Rectangle {
                        id: devRow
                        readonly property var paObj: model.PulseObject
                        readonly property bool isDefault: paObj ? Boolean(paObj.default) : false
                        readonly property string devName: {
                            if (!paObj) return "Audio Output";
                            if (paObj.pulseProperties && paObj.pulseProperties["node.nick"]) return paObj.pulseProperties["node.nick"];
                            return paObj.description || paObj.name || "Audio Output";
                        }

                        Layout.fillWidth: true
                        Layout.preferredHeight: 44
                        radius: 22
                        color: devRow.isDefault
                               ? Qt.rgba(mixerRoot.accentColor.r, mixerRoot.accentColor.g, mixerRoot.accentColor.b, mixerRoot.isDark ? 0.26 : 0.18)
                               : (devMa.containsMouse ? mixerRoot.surfaceHover : mixerRoot.surfaceTile)
                        border.width: devRow.isDefault ? 1 : 0
                        border.color: mixerRoot.accentColor

                        RowLayout {
                            anchors.fill: parent
                            anchors.leftMargin: 14
                            anchors.rightMargin: 14
                            spacing: 10

                            Kirigami.Icon {
                                source: (paObj && paObj.iconName) ? paObj.iconName : "audio-speakers-symbolic"
                                Layout.preferredWidth: 18
                                Layout.preferredHeight: 18
                                isMask: source.toString().indexOf("-symbolic") !== -1
                                color: devRow.isDefault ? mixerRoot.accentColor : Kirigami.Theme.textColor
                            }

                            Text {
                                Layout.fillWidth: true
                                text: devRow.devName
                                elide: Text.ElideRight
                                font.pixelSize: 12
                                font.weight: devRow.isDefault ? Font.DemiBold : Font.Medium
                                color: Kirigami.Theme.textColor
                            }

                            Kirigami.Icon {
                                visible: devRow.isDefault
                                source: "dialog-ok-apply"
                                Layout.preferredWidth: 16
                                Layout.preferredHeight: 16
                                isMask: true
                                color: mixerRoot.accentColor
                            }
                        }

                        MouseArea {
                            id: devMa
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                if (devRow.paObj) {
                                    devRow.paObj.default = true;
                                }
                            }
                        }
                    }
                }
            }

            // Section 2: Playing Applications (Per-App Volume Sliders)
            Text {
                text: "Applications"
                font.pixelSize: 11
                font.weight: Font.DemiBold
                color: Kirigami.Theme.disabledTextColor
                Layout.topMargin: 4
            }

            Text {
                visible: appRepeater.count === 0
                text: "No applications currently playing audio"
                font.pixelSize: 12
                color: Kirigami.Theme.disabledTextColor
                Layout.leftMargin: 4
            }

            ColumnLayout {
                Layout.fillWidth: true
                spacing: 8

                Repeater {
                    id: appRepeater
                    model: activeApps
                    delegate: Rectangle {
                        id: appCard
                        readonly property var paStream: model.PulseObject
                        readonly property int streamPct: paStream ? Math.max(0, Math.min(150, Math.round(paStream.volume / Vol.PulseAudio.NormalVolume * 100))) : 0
                        readonly property bool streamMuted: paStream ? Boolean(paStream.muted) : false
                        readonly property color barCol: (!streamMuted && streamPct > 100) ? (mixerRoot.isDark ? "#fdd663" : "#e37400") : mixerRoot.accentColor

                        Layout.fillWidth: true
                        Layout.preferredHeight: 62
                        radius: 16
                        color: mixerRoot.surfaceTile

                        ColumnLayout {
                            anchors.fill: parent
                            anchors.leftMargin: 12
                            anchors.rightMargin: 12
                            anchors.topMargin: 8
                            anchors.bottomMargin: 8
                            spacing: 4

                            RowLayout {
                                Layout.fillWidth: true
                                spacing: 8

                                Kirigami.Icon {
                                    source: (paStream && paStream.iconName) ? paStream.iconName : "audio-volume-high"
                                    Layout.preferredWidth: 16
                                    Layout.preferredHeight: 16
                                }

                                Text {
                                    Layout.fillWidth: true
                                    text: paStream ? (paStream.name || paStream.description || "Application") : "Application"
                                    elide: Text.ElideRight
                                    font.pixelSize: 12
                                    font.weight: Font.Medium
                                    color: Kirigami.Theme.textColor
                                }

                                Text {
                                    text: appCard.streamMuted ? "Muted" : (appCard.streamPct + "%")
                                    font.pixelSize: 11
                                    color: appCard.streamPct > 100 ? appCard.barCol : Kirigami.Theme.disabledTextColor
                                }
                            }

                            RowLayout {
                                Layout.fillWidth: true
                                spacing: 8

                                Rectangle {
                                    width: 24
                                    height: 24
                                    radius: 12
                                    color: appMuteMa.containsMouse ? mixerRoot.surfaceHover : "transparent"
                                    Kirigami.Icon {
                                        anchors.centerIn: parent
                                        width: 15
                                        height: 15
                                        source: appCard.streamMuted ? "audio-volume-muted-symbolic" : "audio-volume-high-symbolic"
                                        isMask: true
                                        color: appCard.streamMuted ? Kirigami.Theme.disabledTextColor : appCard.barCol
                                    }
                                    MouseArea {
                                        id: appMuteMa
                                        anchors.fill: parent
                                        hoverEnabled: true
                                        cursorShape: Qt.PointingHandCursor
                                        onClicked: if (appCard.paStream) appCard.paStream.muted = !appCard.paStream.muted
                                    }
                                }

                                Item {
                                    id: appSlider
                                    Layout.fillWidth: true
                                    Layout.preferredHeight: 22
                                    readonly property real ratio: appCard.streamMuted ? 0 : Math.min(1.0, appCard.streamPct / mixerRoot.maxVolumePct)

                                    Rectangle {
                                        anchors.verticalCenter: parent.verticalCenter
                                        width: parent.width
                                        height: 8
                                        radius: 4
                                        color: mixerRoot.isDark ? Qt.rgba(1, 1, 1, 0.14) : Qt.rgba(0, 0, 0, 0.12)

                                        Rectangle {
                                            width: Math.max(height, Math.round(parent.width * appSlider.ratio))
                                            height: parent.height
                                            radius: 4
                                            color: appCard.streamMuted ? Kirigami.Theme.disabledTextColor : appCard.barCol
                                        }
                                    }

                                    Rectangle {
                                        anchors.verticalCenter: parent.verticalCenter
                                        x: Math.max(0, Math.min(parent.width - width, Math.round(parent.width * appSlider.ratio - width / 2)))
                                        width: 14
                                        height: 14
                                        radius: 7
                                        color: "#ffffff"
                                        border.width: 2
                                        border.color: appCard.streamMuted ? Kirigami.Theme.disabledTextColor : appCard.barCol
                                    }

                                    MouseArea {
                                        anchors.fill: parent
                                        cursorShape: Qt.PointingHandCursor
                                        function setAppX(mx) {
                                            if (!appCard.paStream) return;
                                            var r = Math.max(0, Math.min(1, mx / Math.max(1, width)));
                                            var pct = Math.round(r * mixerRoot.maxVolumePct);
                                            appCard.paStream.muted = (pct === 0);
                                            appCard.paStream.volume = Math.round(Vol.PulseAudio.NormalVolume * (pct / 100.0));
                                        }
                                        onPressed: function(mouse) { setAppX(mouse.x); }
                                        onPositionChanged: function(mouse) { if (pressed) setAppX(mouse.x); }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }

    // Bottom link to full KDE Audio KCM
    Rectangle {
        Layout.fillWidth: true
        Layout.preferredHeight: 34
        radius: 17
        color: kcmMa.containsMouse ? mixerRoot.surfaceHover : mixerRoot.surfaceTile
        Text {
            anchors.centerIn: parent
            text: "Open full Audio Settings"
            font.pixelSize: 12
            font.weight: Font.Medium
            color: mixerRoot.accentColor
        }
        MouseArea {
            id: kcmMa
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: mixerRoot.openAudioSettings()
        }
    }
}
