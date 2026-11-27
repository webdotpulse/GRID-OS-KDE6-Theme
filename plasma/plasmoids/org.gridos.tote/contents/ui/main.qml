import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import QtCore
import Qt.labs.folderlistmodel

import org.kde.plasma.plasmoid
import org.kde.plasma.plasma5support as Plasma5Support
import org.kde.plasma.private.kicker as Kicker
import org.kde.kirigami as Kirigami

PlasmoidItem {
    id: root

    readonly property bool isDark: Kirigami.Theme.backgroundColor.hslLightness < 0.5
    readonly property color accentColor: Kirigami.Theme.highlightColor
    readonly property color accentTextColor: accentColor.hslLightness > 0.58 ? "#202124" : "#ffffff"
    readonly property color surfaceTile: isDark ? Qt.rgba(1, 1, 1, 0.08) : Qt.rgba(0, 0, 0, 0.055)
    readonly property color surfaceHover: isDark ? Qt.rgba(1, 1, 1, 0.14) : Qt.rgba(0, 0, 0, 0.095)
    readonly property color hairline: isDark ? Qt.rgba(1, 1, 1, 0.12) : Qt.rgba(0, 0, 0, 0.10)

    property string detectedScreenshotsFolder: ""
    property string detectedDownloadsFolder: StandardPaths.standardLocations(StandardPaths.DownloadLocation)[0] || ""
    property int activeTab: 0 // 0 = All, 1 = Captures, 2 = Downloads, 3 = Pinned
    property string toastMessage: ""
    property int seenItemCount: -1

    readonly property int totalItemCount: screenshotsModel.count + downloadsModel.count + pinnedList.length
    readonly property bool hasUnseenItems: seenItemCount < 0 ? totalItemCount > 0 : totalItemCount > seenItemCount

    onExpandedChanged: {
        if (root.expanded) {
            seenItemCount = totalItemCount;
        }
    }

    preferredRepresentation: compactRepresentation
    switchWidth: Kirigami.Units.gridUnit * 16
    switchHeight: Kirigami.Units.gridUnit * 16

    Plasmoid.title: "GRID OS Tote"
    Plasmoid.icon: "folder-download"
    toolTipMainText: "GRID OS Tote"
    toolTipSubText: "Recent screenshots, pinned files & downloads · Click to open"

    Kicker.DragHelper {
        id: dragHelper
        dragIconSize: 40
    }

    Timer {
        id: toastTimer
        interval: 2200
        onTriggered: root.toastMessage = ""
    }

    function showToast(msg) {
        toastMessage = msg;
        toastTimer.restart();
    }

    // Shell runner for folder probe + 1-click Copy Image / File to Clipboard
    Plasma5Support.DataSource {
        id: cmdRunner
        engine: "executable"
        connectedSources: []
        onNewData: function(sourceName, data) {
            var out = (data["stdout"] || "").trim();
            if (out.length > 0 && sourceName.indexOf("GRIDOS_TOTE_PROBE") !== -1) {
                root.detectedScreenshotsFolder = "file://" + out;
            }
            disconnectSource(sourceName);
        }
        function exec(cmd) { connectSource(cmd); }
    }

    Component.onCompleted: {
        cmdRunner.exec("sh -c 'GRIDOS_TOTE_PROBE=1; p=\"\"; if [ -f \"$HOME/.config/spectaclerc\" ]; then loc=$(grep -m1 \"^lastImageSaveLocation=\" \"$HOME/.config/spectaclerc\" | sed \"s/^lastImageSaveLocation=file:\\/\\///\"); [ -n \"$loc\" ] && p=$(dirname \"$loc\"); fi; if [ ! -d \"$p\" ]; then for d in \"$HOME/Afbeeldingen/Schermafdrukken\" \"$HOME/Pictures/Screenshots\" \"$HOME/Afbeeldingen\" \"$HOME/Pictures\"; do [ -d \"$d\" ] && { p=\"$d\"; break; }; done; fi; echo \"$p\"'");
    }

    readonly property var pinnedList: Plasmoid.configuration.pinnedFiles || []

    function isPinned(fileUrlStr) {
        var u = String(fileUrlStr);
        var arr = pinnedList;
        for (var i = 0; i < arr.length; ++i) {
            if (arr[i] === u) return true;
        }
        return false;
    }

    function togglePin(fileUrlStr) {
        var u = String(fileUrlStr);
        var arr = [];
        var found = false;
        for (var i = 0; i < pinnedList.length; ++i) {
            if (pinnedList[i] === u) {
                found = true;
            } else {
                arr.push(pinnedList[i]);
            }
        }
        if (!found) {
            arr.unshift(u);
            showToast("Pinned to Tote");
        } else {
            showToast("Unpinned from Tote");
        }
        Plasmoid.configuration.pinnedFiles = arr;
    }

    function copyFileToClipboard(fileUrlStr, isImg) {
        var cleanPath = String(fileUrlStr).replace(/^file:\/\//, "");
        var escaped = cleanPath.replace(/'/g, "'\\''");
        if (isImg) {
            // Try wl-copy image/png first, fallback to xclip image/png, fallback to Klipper path
            cmdRunner.exec("sh -c 'if command -v wl-copy >/dev/null 2>&1; then wl-copy --type image/png < '\''" + escaped + "'\''; elif command -v xclip >/dev/null 2>&1; then xclip -selection clipboard -t image/png -i '\''" + escaped + "'\''; else qdbus6 org.kde.klipper /klipper setClipboardContents '\''" + escaped + "'\''; fi'");
            showToast("Copied screenshot to clipboard");
        } else {
            cmdRunner.exec("qdbus6 org.kde.klipper /klipper setClipboardContents '" + escaped + "'");
            showToast("Copied file path to clipboard");
        }
    }

    function baseNameOf(urlStr) {
        var s = String(urlStr);
        var idx = s.lastIndexOf("/");
        return idx >= 0 ? decodeURIComponent(s.substring(idx + 1)) : s;
    }

    readonly property url screenshotsUrl: {
        if (Plasmoid.configuration.screenshotsDir && Plasmoid.configuration.screenshotsDir.length > 0)
            return "file://" + Plasmoid.configuration.screenshotsDir;
        if (detectedScreenshotsFolder.length > 0)
            return detectedScreenshotsFolder;
        return StandardPaths.standardLocations(StandardPaths.PicturesLocation)[0] || "";
    }

    readonly property url downloadsUrl: {
        if (Plasmoid.configuration.downloadsDir && Plasmoid.configuration.downloadsDir.length > 0)
            return "file://" + Plasmoid.configuration.downloadsDir;
        return detectedDownloadsFolder;
    }

    FolderListModel {
        id: screenshotsModel
        folder: root.screenshotsUrl
        nameFilters: ["*.png", "*.jpg", "*.jpeg", "*.webp"]
        showDirs: false
        showDotAndDotDot: false
        sortField: FolderListModel.Time
        sortReversed: false
    }

    FolderListModel {
        id: downloadsModel
        folder: root.downloadsUrl
        showDirs: false
        showDotAndDotDot: false
        sortField: FolderListModel.Time
        sortReversed: false
    }

    function formatSize(bytes) {
        if (bytes < 1024) return bytes + " B";
        if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(0) + " KB";
        if (bytes < 1024 * 1024 * 1024) return (bytes / (1024 * 1024)).toFixed(1) + " MB";
        return (bytes / (1024 * 1024 * 1024)).toFixed(2) + " GB";
    }

    // =========================================================================
    // COMPACT REPRESENTATION: GRID OS Holding Space Tote Pill on Shelf
    // =========================================================================
    compactRepresentation: Item {
        Layout.minimumWidth: 38
        Layout.preferredWidth: 38
        Layout.minimumHeight: 34
        Layout.preferredHeight: 36

        Rectangle {
            anchors.centerIn: parent
            width: 34
            height: 34
            radius: 17
            color: root.expanded
                   ? Qt.rgba(root.accentColor.r, root.accentColor.g, root.accentColor.b, root.isDark ? 0.28 : 0.18)
                   : (toteMa.containsMouse ? root.surfaceHover : root.surfaceTile)
            border.width: root.expanded ? 1 : 0
            border.color: root.accentColor
            Behavior on color { ColorAnimation { duration: 120 } }

            Kirigami.Icon {
                anchors.centerIn: parent
                width: 18
                height: 18
                source: "folder-download-symbolic"
                isMask: true
                color: root.expanded ? root.accentColor : Kirigami.Theme.textColor
            }

            Rectangle {
                visible: Boolean(Plasmoid.configuration.showIndicatorDot) && root.hasUnseenItems
                anchors.right: parent.right
                anchors.top: parent.top
                anchors.margins: 4
                width: 7
                height: 7
                radius: 4
                color: root.accentColor
            }
        }

        MouseArea {
            id: toteMa
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: root.expanded = !root.expanded
        }
    }

    // =========================================================================
    // FULL REPRESENTATION: GRID OS Holding Space Bubble (Pinned + Captures + Downloads)
    // =========================================================================
    fullRepresentation: Item {
        Layout.preferredWidth: 396
        Layout.preferredHeight: 472
        Layout.minimumWidth: 356
        Layout.minimumHeight: 400

        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 16
            spacing: 12

            // Header + Filter Pills
            RowLayout {
                Layout.fillWidth: true
                spacing: 6

                Text {
                    text: "Tote"
                    font.pixelSize: 16
                    font.weight: Font.DemiBold
                    color: Kirigami.Theme.textColor
                    Layout.fillWidth: true
                }

                component ToteTab: Rectangle {
                    id: ttab
                    property string label: ""
                    property bool active: false
                    signal clicked()
                    height: 28
                    width: ttLbl.implicitWidth + 16
                    radius: 14
                    color: ttab.active ? root.accentColor : (ttMa.containsMouse ? root.surfaceHover : root.surfaceTile)
                    Text {
                        id: ttLbl
                        anchors.centerIn: parent
                        text: ttab.label
                        font.pixelSize: 11
                        font.weight: Font.DemiBold
                        color: ttab.active ? root.accentTextColor : Kirigami.Theme.textColor
                    }
                    MouseArea {
                        id: ttMa
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: ttab.clicked()
                    }
                }

                ToteTab { label: "All"; active: root.activeTab === 0; onClicked: root.activeTab = 0 }
                ToteTab { label: "Pinned"; active: root.activeTab === 3; onClicked: root.activeTab = 3 }
                ToteTab { label: "Captures"; active: root.activeTab === 1; onClicked: root.activeTab = 1 }
                ToteTab { label: "Downloads"; active: root.activeTab === 2; onClicked: root.activeTab = 2 }
            }

            // Transient Feedback Toast
            Rectangle {
                visible: root.toastMessage.length > 0
                Layout.fillWidth: true
                Layout.preferredHeight: 28
                radius: 14
                color: Qt.rgba(root.accentColor.r, root.accentColor.g, root.accentColor.b, root.isDark ? 0.24 : 0.16)
                Text {
                    anchors.centerIn: parent
                    text: root.toastMessage
                    font.pixelSize: 11
                    font.weight: Font.DemiBold
                    color: root.accentColor
                }
            }

            Flickable {
                Layout.fillWidth: true
                Layout.fillHeight: true
                contentHeight: contentCol.implicitHeight
                clip: true

                ColumnLayout {
                    id: contentCol
                    width: parent.width
                    spacing: 12

                    // SECTION 0: Pinned Files
                    ColumnLayout {
                        Layout.fillWidth: true
                        spacing: 6
                        visible: (root.activeTab === 0 && root.pinnedList.length > 0) || root.activeTab === 3

                        Text {
                            text: "Pinned files"
                            font.pixelSize: 11
                            font.weight: Font.DemiBold
                            color: Kirigami.Theme.disabledTextColor
                        }

                        Text {
                            visible: root.pinnedList.length === 0
                            text: "Click the pin icon on any capture or download to keep it here."
                            font.pixelSize: 12
                            color: Kirigami.Theme.disabledTextColor
                            wrapMode: Text.WordWrap
                            Layout.fillWidth: true
                        }

                        Repeater {
                            model: root.pinnedList
                            delegate: Rectangle {
                                Layout.fillWidth: true
                                Layout.preferredHeight: 42
                                radius: 14
                                color: pinRowMa.containsMouse ? root.surfaceHover : root.surfaceTile

                                RowLayout {
                                    anchors.fill: parent
                                    anchors.leftMargin: 10
                                    anchors.rightMargin: 8
                                    spacing: 8

                                    Kirigami.Icon {
                                        source: "window-pin"
                                        Layout.preferredWidth: 16
                                        Layout.preferredHeight: 16
                                        isMask: true
                                        color: root.accentColor
                                    }
                                    Text {
                                        Layout.fillWidth: true
                                        text: root.baseNameOf(modelData)
                                        elide: Text.ElideMiddle
                                        font.pixelSize: 12
                                        font.weight: Font.Medium
                                        color: Kirigami.Theme.textColor
                                    }
                                    Rectangle {
                                        width: 26; height: 26; radius: 13
                                        z: 2
                                        color: unpinMa.containsMouse ? root.surfaceHover : "transparent"
                                        Kirigami.Icon {
                                            anchors.centerIn: parent
                                            width: 14; height: 14
                                            source: "window-close"
                                            isMask: true
                                            color: Kirigami.Theme.disabledTextColor
                                        }
                                        MouseArea {
                                            id: unpinMa
                                            anchors.fill: parent
                                            hoverEnabled: true
                                            cursorShape: Qt.PointingHandCursor
                                            onClicked: root.togglePin(modelData)
                                        }
                                    }
                                }

                                MouseArea {
                                    id: pinRowMa
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: { Qt.openUrlExternally(modelData); root.expanded = false; }
                                }
                            }
                        }
                    }

                    // SECTION 1: Recent Screenshots (with Hover Copy + Pin pills!)
                    ColumnLayout {
                        Layout.fillWidth: true
                        spacing: 8
                        visible: root.activeTab === 0 || root.activeTab === 1

                        RowLayout {
                            Layout.fillWidth: true
                            Text {
                                text: "Screen captures"
                                font.pixelSize: 11
                                font.weight: Font.DemiBold
                                color: Kirigami.Theme.disabledTextColor
                                Layout.fillWidth: true
                            }
                            Text {
                                text: "Hover to copy or pin · Drag into apps"
                                font.pixelSize: 10
                                color: Kirigami.Theme.disabledTextColor
                                opacity: 0.75
                            }
                        }

                        Text {
                            visible: screenshotsModel.count === 0
                            text: "No recent screenshots yet — take one from Quick Settings!"
                            font.pixelSize: 12
                            color: Kirigami.Theme.disabledTextColor
                            wrapMode: Text.WordWrap
                            Layout.fillWidth: true
                        }

                        GridLayout {
                            Layout.fillWidth: true
                            columns: 2
                            columnSpacing: 8
                            rowSpacing: 8
                            visible: screenshotsModel.count > 0

                            Repeater {
                                model: screenshotsModel
                                delegate: Rectangle {
                                    id: shotTile
                                    readonly property bool pinned: root.isPinned(fileUrl)
                                    visible: index < (root.activeTab === 1 ? Math.max(8, Plasmoid.configuration.maxCaptures || 4) : (Plasmoid.configuration.maxCaptures || 4))
                                    Layout.fillWidth: true
                                    Layout.preferredHeight: visible ? 96 : 0
                                    radius: 14
                                    color: root.surfaceTile
                                    border.width: shotMa.containsMouse ? 2 : 1
                                    border.color: shotMa.containsMouse ? root.accentColor : root.hairline
                                    clip: true

                                    Image {
                                        anchors.fill: parent
                                        source: fileUrl
                                        fillMode: Image.PreserveAspectCrop
                                        asynchronous: true
                                        sourceSize.width: 240
                                        sourceSize.height: 140
                                    }

                                    // Top-right Hover Copy + Pin Action Pills
                                    Row {
                                        anchors.top: parent.top
                                        anchors.right: parent.right
                                        anchors.margins: 6
                                        spacing: 4
                                        z: 3
                                        visible: shotMa.containsMouse || copyBtnMa.containsMouse || pinBtnMa.containsMouse || shotTile.pinned

                                        Rectangle {
                                            width: 26; height: 26; radius: 13
                                            color: copyBtnMa.containsMouse ? root.accentColor : Qt.rgba(0.12, 0.13, 0.15, 0.82)
                                            Kirigami.Icon {
                                                anchors.centerIn: parent
                                                width: 14; height: 14
                                                source: "edit-copy"
                                                isMask: true
                                                color: copyBtnMa.containsMouse ? root.accentTextColor : "#ffffff"
                                            }
                                            QQC2.ToolTip.visible: copyBtnMa.containsMouse
                                            QQC2.ToolTip.text: "Copy screenshot"
                                            QQC2.ToolTip.delay: 250
                                            MouseArea {
                                                id: copyBtnMa
                                                anchors.fill: parent
                                                hoverEnabled: true
                                                cursorShape: Qt.PointingHandCursor
                                                onClicked: root.copyFileToClipboard(fileUrl, true)
                                            }
                                        }

                                        Rectangle {
                                            width: 26; height: 26; radius: 13
                                            color: (shotTile.pinned || pinBtnMa.containsMouse) ? root.accentColor : Qt.rgba(0.12, 0.13, 0.15, 0.82)
                                            Kirigami.Icon {
                                                anchors.centerIn: parent
                                                width: 14; height: 14
                                                source: "window-pin"
                                                isMask: true
                                                color: (shotTile.pinned || pinBtnMa.containsMouse) ? root.accentTextColor : "#ffffff"
                                            }
                                            QQC2.ToolTip.visible: pinBtnMa.containsMouse
                                            QQC2.ToolTip.text: shotTile.pinned ? "Unpin from Tote" : "Pin to Tote"
                                            QQC2.ToolTip.delay: 250
                                            MouseArea {
                                                id: pinBtnMa
                                                anchors.fill: parent
                                                hoverEnabled: true
                                                cursorShape: Qt.PointingHandCursor
                                                onClicked: root.togglePin(fileUrl)
                                            }
                                        }
                                    }

                                    Rectangle {
                                        anchors.left: parent.left
                                        anchors.right: parent.right
                                        anchors.bottom: parent.bottom
                                        height: 24
                                        color: Qt.rgba(0, 0, 0, 0.60)

                                        Text {
                                            anchors.fill: parent
                                            anchors.leftMargin: 8
                                            anchors.rightMargin: 8
                                            verticalAlignment: Text.AlignVCenter
                                            text: fileName
                                            elide: Text.ElideRight
                                            font.pixelSize: 10
                                            color: "#ffffff"
                                        }
                                    }

                                    MouseArea {
                                        id: shotMa
                                        anchors.fill: parent
                                        hoverEnabled: true
                                        cursorShape: Qt.PointingHandCursor
                                        property real px: 0
                                        property real py: 0
                                        property bool dragged: false

                                        onPressed: function(mouse) { px = mouse.x; py = mouse.y; dragged = false; }
                                        onPositionChanged: function(mouse) {
                                            if ((mouse.buttons & Qt.LeftButton) && !dragged) {
                                                var dx = mouse.x - px; var dy = mouse.y - py;
                                                if (dx * dx + dy * dy > 64) {
                                                    dragged = true;
                                                    dragHelper.startDrag(root, fileUrl, "image-x-generic");
                                                }
                                            }
                                        }
                                        onClicked: {
                                            if (!dragged) {
                                                Qt.openUrlExternally(fileUrl);
                                                root.expanded = false;
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }

                    // SECTION 2: Recent Downloads (with Pin & Copy path buttons!)
                    ColumnLayout {
                        Layout.fillWidth: true
                        spacing: 6
                        visible: root.activeTab === 0 || root.activeTab === 2

                        Text {
                            text: "Recent downloads"
                            font.pixelSize: 11
                            font.weight: Font.DemiBold
                            color: Kirigami.Theme.disabledTextColor
                        }

                        Text {
                            visible: downloadsModel.count === 0
                            text: "Downloads folder is empty"
                            font.pixelSize: 12
                            color: Kirigami.Theme.disabledTextColor
                        }

                        Repeater {
                            model: downloadsModel
                            delegate: Rectangle {
                                id: dlRow
                                readonly property bool pinned: root.isPinned(fileUrl)
                                visible: index < (root.activeTab === 2 ? Math.max(10, Plasmoid.configuration.maxDownloads || 5) : (Plasmoid.configuration.maxDownloads || 5))
                                Layout.fillWidth: true
                                Layout.preferredHeight: visible ? 46 : 0
                                radius: 14
                                color: dlMa.containsMouse ? root.surfaceHover : root.surfaceTile

                                RowLayout {
                                    anchors.fill: parent
                                    anchors.leftMargin: 10
                                    anchors.rightMargin: 8
                                    spacing: 8

                                    Kirigami.Icon {
                                        source: {
                                            var ext = (fileSuffix || "").toLowerCase();
                                            if (ext === "pdf") return "application-pdf";
                                            if (ext === "png" || ext === "jpg" || ext === "jpeg" || ext === "webp" || ext === "svg") return "image-x-generic";
                                            if (ext === "zip" || ext === "tar" || ext === "gz" || ext === "7z" || ext === "deb") return "application-x-archive";
                                            if (ext === "mp4" || ext === "mkv" || ext === "webm") return "video-x-generic";
                                            if (ext === "mp3" || ext === "flac" || ext === "wav") return "audio-x-generic";
                                            return "text-plain";
                                        }
                                        Layout.preferredWidth: 26
                                        Layout.preferredHeight: 26
                                    }

                                    ColumnLayout {
                                        Layout.fillWidth: true
                                        spacing: 1
                                        Text {
                                            Layout.fillWidth: true
                                            text: fileName
                                            elide: Text.ElideMiddle
                                            font.pixelSize: 12
                                            font.weight: Font.Medium
                                            color: Kirigami.Theme.textColor
                                        }
                                        Text {
                                            text: root.formatSize(fileSize)
                                            font.pixelSize: 10
                                            color: Kirigami.Theme.disabledTextColor
                                        }
                                    }

                                    Rectangle {
                                        width: 26; height: 26; radius: 13
                                        z: 2
                                        visible: dlMa.containsMouse || dlPinMa.containsMouse || dlRow.pinned
                                        color: dlRow.pinned ? root.accentColor : (dlPinMa.containsMouse ? root.surfaceHover : "transparent")
                                        Kirigami.Icon {
                                            anchors.centerIn: parent
                                            width: 14; height: 14
                                            source: "window-pin"
                                            isMask: true
                                            color: dlRow.pinned ? root.accentTextColor : Kirigami.Theme.disabledTextColor
                                        }
                                        MouseArea {
                                            id: dlPinMa
                                            anchors.fill: parent
                                            hoverEnabled: true
                                            cursorShape: Qt.PointingHandCursor
                                            onClicked: root.togglePin(fileUrl)
                                        }
                                    }
                                }

                                MouseArea {
                                    id: dlMa
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    cursorShape: Qt.PointingHandCursor
                                    property real px: 0
                                    property real py: 0
                                    property bool dragged: false

                                    onPressed: function(mouse) { px = mouse.x; py = mouse.y; dragged = false; }
                                    onPositionChanged: function(mouse) {
                                        if ((mouse.buttons & Qt.LeftButton) && !dragged) {
                                            var dx = mouse.x - px; var dy = mouse.y - py;
                                            if (dx * dx + dy * dy > 64) {
                                                dragged = true;
                                                dragHelper.startDrag(root, fileUrl, "text-plain");
                                            }
                                        }
                                    }
                                    onClicked: {
                                        if (!dragged) {
                                            Qt.openUrlExternally(fileUrl);
                                            root.expanded = false;
                                        }
                                    }
                                }
                            }
                        }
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
                    color: oShotMa.containsMouse ? root.surfaceHover : root.surfaceTile
                    Text {
                        anchors.centerIn: parent
                        text: "Open Captures"
                        font.pixelSize: 12
                        font.weight: Font.Medium
                        color: root.accentColor
                    }
                    MouseArea {
                        id: oShotMa
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: { Qt.openUrlExternally(root.screenshotsUrl); root.expanded = false; }
                    }
                }

                Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 34
                    radius: 17
                    color: oDlMa.containsMouse ? root.surfaceHover : root.surfaceTile
                    Text {
                        anchors.centerIn: parent
                        text: "Open Downloads"
                        font.pixelSize: 12
                        font.weight: Font.Medium
                        color: root.accentColor
                    }
                    MouseArea {
                        id: oDlMa
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: { Qt.openUrlExternally(root.downloadsUrl); root.expanded = false; }
                    }
                }
            }
        }
    }
}
