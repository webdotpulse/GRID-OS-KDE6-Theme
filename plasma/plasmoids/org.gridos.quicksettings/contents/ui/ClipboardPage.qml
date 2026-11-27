import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.kitemmodels as KItemModels
import org.kde.plasma.private.clipboard as Clipboard

// GRID OS Material You Clipboard History Sub-Page (Native Plasma 6 HistoryModel — instant & live)
ColumnLayout {
    id: clipPageRoot
    property bool isDark: true
    property color accentColor: Kirigami.Theme.highlightColor
    property color surfaceTile: Qt.rgba(1, 1, 1, 0.08)
    property color surfaceHover: Qt.rgba(1, 1, 1, 0.14)
    property color hairline: Qt.rgba(1, 1, 1, 0.12)
    property var clipModel: null

    readonly property color accentTextColor: accentColor.hslLightness > 0.58 ? "#202124" : "#ffffff"
    property string filterText: ""
    property string copiedNotice: ""

    spacing: 10

    Timer {
        id: noticeTimer
        interval: 1500
        onTriggered: clipPageRoot.copiedNotice = ""
    }

    KItemModels.KSortFilterProxyModel {
        id: filteredClipModel
        sourceModel: clipPageRoot.clipModel
        filterRoleName: "display"
        filterString: clipPageRoot.filterText
        filterCaseSensitivity: Qt.CaseInsensitive
    }

    function cleanPreview(raw) {
        if (!raw) return "";
        return String(raw).replace(/\s+/g, " ").trim();
    }

    onVisibleChanged: {
        if (visible) {
            searchInput.text = "";
            filterText = "";
        }
    }

    // Search Pill + Status Badge
    Rectangle {
        Layout.fillWidth: true
        Layout.preferredHeight: 38
        radius: 19
        color: clipPageRoot.surfaceTile
        border.width: 1
        border.color: searchInput.activeFocus ? clipPageRoot.accentColor : clipPageRoot.hairline

        RowLayout {
            anchors.fill: parent
            anchors.leftMargin: 12
            anchors.rightMargin: 10
            spacing: 8

            Kirigami.Icon {
                source: "edit-find"
                Layout.preferredWidth: 15
                Layout.preferredHeight: 15
                isMask: true
                color: Kirigami.Theme.disabledTextColor
            }

            TextInput {
                id: searchInput
                Layout.fillWidth: true
                color: Kirigami.Theme.textColor
                font.pixelSize: 12
                selectByMouse: true
                clip: true
                onTextChanged: clipPageRoot.filterText = text

                Text {
                    anchors.fill: parent
                    verticalAlignment: Text.AlignVCenter
                    text: "Filter clipboard history..."
                    color: Kirigami.Theme.disabledTextColor
                    font.pixelSize: 12
                    visible: searchInput.text.length === 0
                }
            }

            Rectangle {
                visible: searchInput.text.length > 0 && clipPageRoot.copiedNotice.length === 0
                Layout.preferredWidth: 20
                Layout.preferredHeight: 20
                radius: 10
                color: clearSearchMa.containsMouse ? clipPageRoot.surfaceHover : "transparent"
                Kirigami.Icon {
                    anchors.centerIn: parent
                    width: 11
                    height: 11
                    source: "window-close"
                    isMask: true
                    color: Kirigami.Theme.disabledTextColor
                }
                MouseArea {
                    id: clearSearchMa
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: {
                        searchInput.text = "";
                        clipPageRoot.filterText = "";
                    }
                }
            }

            Rectangle {
                visible: clipPageRoot.copiedNotice.length > 0
                height: 22
                width: noticeTxt.implicitWidth + 14
                radius: 11
                color: clipPageRoot.accentColor
                Text {
                    id: noticeTxt
                    anchors.centerIn: parent
                    text: clipPageRoot.copiedNotice
                    font.pixelSize: 10
                    font.weight: Font.DemiBold
                    color: clipPageRoot.accentTextColor
                }
            }
        }
    }

    // Live Clipboard Entries List
    ListView {
        id: clipListView
        Layout.fillWidth: true
        Layout.preferredHeight: 280
        clip: true
        spacing: 7
        model: filteredClipModel

        delegate: Rectangle {
            id: clipCard
            width: ListView.view.width
            implicitHeight: cCol.implicitHeight + 18
            height: implicitHeight
            radius: 15
            readonly property bool isTopActive: index === 0 && clipPageRoot.filterText.length === 0
            readonly property string itemUuid: model.uuid || ""
            readonly property string previewText: clipPageRoot.cleanPreview(model.display)

            color: (cMa.containsMouse || delMa.containsMouse) ? clipPageRoot.surfaceHover : clipPageRoot.surfaceTile
            border.width: 1
            border.color: clipCard.isTopActive
                          ? Qt.rgba(clipPageRoot.accentColor.r, clipPageRoot.accentColor.g, clipPageRoot.accentColor.b, 0.55)
                          : clipPageRoot.hairline
            Behavior on color { ColorAnimation { duration: 110 } }

            // Declared before cCol so the per-item delete MouseArea sits above cMa in z-order
            MouseArea {
                id: cMa
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: {
                    if (clipPageRoot.clipModel && clipCard.itemUuid.length > 0) {
                        clipPageRoot.clipModel.moveToTop(clipCard.itemUuid);
                        clipPageRoot.copiedNotice = "Copied to clipboard";
                        noticeTimer.restart();
                    }
                }
            }

            ColumnLayout {
                id: cCol
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.top: parent.top
                anchors.margins: 10
                spacing: 4

                RowLayout {
                    Layout.fillWidth: true
                    spacing: 6

                    Rectangle {
                        visible: clipCard.isTopActive
                        width: 48
                        height: 17
                        radius: 8.5
                        color: clipPageRoot.accentColor
                        Text {
                            anchors.centerIn: parent
                            text: "Active"
                            font.pixelSize: 9
                            font.weight: Font.Bold
                            color: clipPageRoot.accentTextColor
                        }
                    }

                    Text {
                        Layout.fillWidth: true
                        text: clipCard.isTopActive ? "Current clipboard" : ("History #" + (index + 1))
                        font.pixelSize: 10
                        font.weight: Font.DemiBold
                        color: clipCard.isTopActive ? clipPageRoot.accentColor : Kirigami.Theme.disabledTextColor
                    }

                    // Delete individual entry button
                    Rectangle {
                        Layout.preferredWidth: 22
                        Layout.preferredHeight: 22
                        radius: 11
                        visible: cMa.containsMouse || delMa.containsMouse
                        color: delMa.containsMouse ? clipPageRoot.surfaceHover : "transparent"

                        Kirigami.Icon {
                            anchors.centerIn: parent
                            width: 11
                            height: 11
                            source: "window-close"
                            isMask: true
                            color: Kirigami.Theme.disabledTextColor
                        }

                        MouseArea {
                            id: delMa
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                if (clipPageRoot.clipModel && clipCard.itemUuid.length > 0) {
                                    clipPageRoot.clipModel.remove(clipCard.itemUuid);
                                }
                            }
                        }
                    }
                }

                Text {
                    Layout.fillWidth: true
                    text: clipCard.previewText.length > 0 ? clipCard.previewText : "(Image / binary item)"
                    textFormat: Text.PlainText
                    wrapMode: Text.Wrap
                    maximumLineCount: 2
                    elide: Text.ElideRight
                    font.pixelSize: 12
                    color: Kirigami.Theme.textColor
                }
            }
        }

        ColumnLayout {
            anchors.centerIn: parent
            visible: clipListView.count === 0
            spacing: 8
            Kirigami.Icon {
                Layout.alignment: Qt.AlignHCenter
                source: "edit-paste-symbolic"
                Layout.preferredWidth: 30
                Layout.preferredHeight: 30
                isMask: true
                color: Kirigami.Theme.disabledTextColor
                opacity: 0.65
            }
            Text {
                Layout.alignment: Qt.AlignHCenter
                text: clipPageRoot.filterText.length > 0 ? "No matching clipboard entries" : "Clipboard history is empty"
                font.pixelSize: 12
                color: Kirigami.Theme.disabledTextColor
            }
        }
    }

    // Bottom Actions Row
    RowLayout {
        Layout.fillWidth: true
        spacing: 8

        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 34
            radius: 17
            color: clearClipMa.containsMouse ? clipPageRoot.surfaceHover : clipPageRoot.surfaceTile
            opacity: (clipPageRoot.clipModel && clipPageRoot.clipModel.count > 0) ? 1.0 : 0.45
            Text {
                anchors.centerIn: parent
                text: "Clear history"
                font.pixelSize: 12
                font.weight: Font.Medium
                color: Kirigami.Theme.textColor
            }
            MouseArea {
                id: clearClipMa
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: {
                    if (clipPageRoot.clipModel && clipPageRoot.clipModel.count > 0) {
                        clipPageRoot.clipModel.clearHistory();
                        clipPageRoot.copiedNotice = "Clipboard cleared";
                        noticeTimer.restart();
                    }
                }
            }
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 34
            radius: 17
            color: cfgClipMa.containsMouse ? clipPageRoot.surfaceHover : clipPageRoot.surfaceTile
            Text {
                anchors.centerIn: parent
                text: "Clipboard Settings"
                font.pixelSize: 12
                font.weight: Font.Medium
                color: clipPageRoot.accentColor
            }
            MouseArea {
                id: cfgClipMa
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: klipperIface.configure()
            }
        }
    }

    Clipboard.KlipperInterface {
        id: klipperIface
    }
}
