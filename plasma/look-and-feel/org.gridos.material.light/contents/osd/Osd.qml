import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.workspace.osd

// GRID OS Material You Floating Pill On-Screen Display (Volume / Brightness / Keyboard OSD)
OsdWindow {
    id: osdWindow

    LayoutMirroring.enabled: Application.layoutDirection === Qt.RightToLeft
    LayoutMirroring.childrenInherit: true

    property alias timeout: osd.timeout
    property alias osdValue: osd.osdValue
    property alias osdMaxValue: osd.osdMaxValue
    property alias osdAdditionalText: osd.osdAdditionalText
    property alias icon: osd.icon
    property alias showingProgress: osd.showingProgress

    width: Math.max(Math.min(Screen.desktopAvailableWidth / 2, mainItem.implicitWidth), 296) + leftPadding + rightPadding
    height: mainItem.implicitHeight + topPadding + bottomPadding

    mainItem: Item {
        id: osd
        property int timeout: 1800
        property var osdValue
        property int osdMaxValue: 100
        property string osdAdditionalText: ""
        property string icon: ""
        property bool showingProgress: false

        readonly property bool isDark: Kirigami.Theme.backgroundColor.hslLightness < 0.5
        readonly property color accentColor: Kirigami.Theme.highlightColor
        readonly property real numericVal: Number(osdValue) || 0
        readonly property bool boosted: showingProgress && numericVal > 100
        readonly property color barColor: boosted ? (isDark ? "#fdd663" : "#e37400") : accentColor

        implicitWidth: osdRow.implicitWidth + 28
        implicitHeight: 54

        RowLayout {
            id: osdRow
            anchors.fill: parent
            anchors.leftMargin: 12
            anchors.rightMargin: 14
            spacing: 12

            // Circular GRID OS Material You Icon Badge
            Rectangle {
                visible: osd.icon.length > 0
                Layout.preferredWidth: 34
                Layout.preferredHeight: 34
                radius: 17
                color: Qt.rgba(osd.barColor.r, osd.barColor.g, osd.barColor.b, osd.isDark ? 0.24 : 0.16)

                Kirigami.Icon {
                    anchors.centerIn: parent
                    width: 20
                    height: 20
                    source: osd.icon
                    isMask: true
                    color: osd.barColor
                }
            }

            // Progress Bar OR Text Readout
            ColumnLayout {
                Layout.fillWidth: true
                spacing: 4

                Text {
                    visible: (!osd.showingProgress && String(osd.osdValue || "").length > 0) || osd.osdAdditionalText.length > 0
                    Layout.fillWidth: true
                    text: osd.showingProgress ? osd.osdAdditionalText : String(osd.osdValue || "")
                    elide: Text.ElideRight
                    font.pixelSize: 13
                    font.weight: Font.DemiBold
                    color: Kirigami.Theme.textColor
                }

                RowLayout {
                    visible: osd.showingProgress
                    Layout.fillWidth: true
                    spacing: 10

                    // Thick GRID OS Pill Track
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.minimumWidth: 150
                        Layout.preferredHeight: 12
                        radius: 6
                        color: osd.isDark ? Qt.rgba(1, 1, 1, 0.14) : Qt.rgba(0, 0, 0, 0.12)

                        // 100% notch when max > 100
                        Rectangle {
                            visible: osd.osdMaxValue > 100
                            x: Math.round(parent.width * (100.0 / Math.max(100, osd.osdMaxValue)))
                            y: 2
                            width: 2
                            height: parent.height - 4
                            radius: 1
                            color: Kirigami.Theme.textColor
                            opacity: 0.35
                        }

                        Rectangle {
                            readonly property real ratio: Math.max(0, Math.min(1, osd.numericVal / Math.max(1, osd.osdMaxValue)))
                            width: osd.numericVal <= 0 ? 0 : Math.max(height, Math.round(parent.width * ratio))
                            height: parent.height
                            radius: 6
                            color: osd.barColor
                            Behavior on width { NumberAnimation { duration: 75; easing.type: Easing.OutCubic } }
                        }
                    }

                    Text {
                        text: Math.round(osd.numericVal) + "%"
                        font.pixelSize: 12
                        font.weight: Font.DemiBold
                        color: osd.boosted ? osd.barColor : Kirigami.Theme.textColor
                        Layout.preferredWidth: 38
                        horizontalAlignment: Text.AlignRight
                    }
                }
            }
        }
    }
}
