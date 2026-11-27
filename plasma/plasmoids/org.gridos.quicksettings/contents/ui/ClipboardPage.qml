import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasma5support as Plasma5Support

// GRID OS Material You Clipboard History Sub-Page (backed by KDE Klipper D-Bus)
ColumnLayout {
    id: clipPageRoot
    property bool isDark: true
    property color accentColor: Kirigami.Theme.highlightColor
    property color surfaceTile: Qt.rgba(1, 1, 1, 0.08)
    property color surfaceHover: Qt.rgba(1, 1, 1, 0.14)
    property color hairline: Qt.rgba(1, 1, 1, 0.12)
    signal itemCopied(string label)
    signal openClipboardSettings()

    readonly property color accentTextColor: accentColor.hslLightness > 0.58 ? "#202124" : "#ffffff"
    property var clipItems: []
    property string filterText: ""
    property string copiedNotice: ""

    spacing: 10

    Timer {
        id: noticeTimer
        interval: 1500
        onTriggered: clipPageRoot.copiedNotice = ""
    }

    Plasma5Support.DataSource {
        id: clipRunner
        engine: "executable"
        connectedSources: []
        onNewData: function(sourceName, data) {
            var out = (data["stdout"] || "").trim();
            if (sourceName.indexOf("GRIDOS_CLIP_LIST") !== -1) {
                try {
                    var parsed = JSON.parse(out);
                    if (Array.isArray(parsed)) {
                        clipPageRoot.clipItems = parsed;
                    }
                } catch (e) {
                    clipPageRoot.clipItems = [];
                }
            } else if (sourceName.indexOf("GRIDOS_CLIP_ACT") !== -1) {
                clipPageRoot.refreshHistory();
            }
            disconnectSource(sourceName);
        }
        function exec(cmd) { connectSource(cmd); }
    }

    function refreshHistory() {
        var py = "import json, subprocess\n"
               + "items = []\n"
               + "for i in range(18):\n"
               + "    p = subprocess.run(['qdbus6', 'org.kde.klipper', '/klipper', 'getClipboardHistoryItem', str(i)], capture_output=True, text=True)\n"
               + "    if p.returncode != 0:\n"
               + "        break\n"
               + "    txt = p.stdout.rstrip('\\n')\n"
               + "    if not txt:\n"
               + "        break\n"
               + "    preview = ' '.join(txt.split())[:140]\n"
               + "    items.append({'index': i, 'preview': preview, 'chars': len(txt)})\n"
               + "print(json.dumps(items))\n";
        clipRunner.exec("GRIDOS_CLIP_LIST=1 python3 -c " + JSON.stringify(py));
    }

    function activateItem(idx) {
        var py = "import subprocess, sys\n"
               + "i = sys.argv[1]\n"
               + "p = subprocess.run(['qdbus6', 'org.kde.klipper', '/klipper', 'getClipboardHistoryItem', i], capture_output=True, text=True)\n"
               + "if p.returncode == 0 and p.stdout:\n"
               + "    subprocess.run(['qdbus6', 'org.kde.klipper', '/klipper', 'setClipboardContents', p.stdout.rstrip('\\n')])\n";
        clipRunner.exec("GRIDOS_CLIP_ACT=1 python3 -c " + JSON.stringify(py) + " " + idx);
        copiedNotice = "Copied to clipboard";
        noticeTimer.restart();
        itemCopied("Copied");
    }

    function clearHistory() {
        clipRunner.exec("GRIDOS_CLIP_ACT=1 qdbus6 org.kde.klipper /klipper clearClipboardHistory");
        clipItems = [];
        copiedNotice = "Clipboard cleared";
        noticeTimer.restart();
    }

    readonly property var filteredItems: {
        var q = filterText.trim().toLowerCase();
        if (q.length === 0) return clipItems;
        var res = [];
        for (var i = 0; i < clipItems.length; ++i) {
            if ((clipItems[i].preview || "").toLowerCase().indexOf(q) !== -1) {
                res.push(clipItems[i]);
            }
        }
        return res;
    }

    onVisibleChanged: {
        if (visible) {
            filterText = "";
            refreshHistory();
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
                text: clipPageRoot.filterText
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

    // Clipboard Entries List
    ListView {
        Layout.fillWidth: true
        Layout.preferredHeight: 270
        clip: true
        spacing: 7
        model: clipPageRoot.filteredItems

        delegate: Rectangle {
            width: ListView.view.width
            implicitHeight: cCol.implicitHeight + 18
            height: implicitHeight
            radius: 15
            color: cMa.containsMouse ? clipPageRoot.surfaceHover : clipPageRoot.surfaceTile
            border.width: modelData.index === 0 ? 1 : 1
            border.color: modelData.index === 0
                          ? Qt.rgba(clipPageRoot.accentColor.r, clipPageRoot.accentColor.g, clipPageRoot.accentColor.b, 0.55)
                          : clipPageRoot.hairline
            Behavior on color { ColorAnimation { duration: 110 } }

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
                        visible: modelData.index === 0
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
                        text: modelData.index === 0 ? "Current clipboard" : ("History #" + (modelData.index + 1))
                        font.pixelSize: 10
                        font.weight: Font.DemiBold
                        color: modelData.index === 0 ? clipPageRoot.accentColor : Kirigami.Theme.disabledTextColor
                    }

                    Text {
                        text: modelData.chars + " chars"
                        font.pixelSize: 10
                        color: Kirigami.Theme.disabledTextColor
                    }
                }

                Text {
                    Layout.fillWidth: true
                    text: modelData.preview || ""
                    textFormat: Text.PlainText
                    wrapMode: Text.Wrap
                    maximumLineCount: 2
                    elide: Text.ElideRight
                    font.pixelSize: 12
                    color: Kirigami.Theme.textColor
                }
            }

            MouseArea {
                id: cMa
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: clipPageRoot.activateItem(modelData.index)
            }
        }

        ColumnLayout {
            anchors.centerIn: parent
            visible: parent.count === 0
            spacing: 8
            Kirigami.Icon {
                Layout.alignment: Qt.AlignHCenter
                source: "edit-paste"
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
            opacity: clipPageRoot.clipItems.length > 0 ? 1.0 : 0.45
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
                onClicked: clipPageRoot.clearHistory()
            }
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 34
            radius: 17
            color: refClipMa.containsMouse ? clipPageRoot.surfaceHover : clipPageRoot.surfaceTile
            Text {
                anchors.centerIn: parent
                text: "Refresh"
                font.pixelSize: 12
                font.weight: Font.Medium
                color: clipPageRoot.accentColor
            }
            MouseArea {
                id: refClipMa
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: clipPageRoot.refreshHistory()
            }
        }
    }
}
