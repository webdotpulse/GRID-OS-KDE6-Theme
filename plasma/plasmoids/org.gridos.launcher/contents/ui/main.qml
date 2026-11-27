import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PlasmaComponents3
import org.kde.plasma.private.kicker as Kicker
import org.kde.plasma.private.sessions as Sessions
import org.kde.kirigami as Kirigami

PlasmoidItem {
    id: root

    // Adaptive GRID OS Material You palette synced dynamically to KDE's active accent
    readonly property bool isDark: Kirigami.Theme.backgroundColor.hslLightness < 0.5
    readonly property color accentColor: Kirigami.Theme.highlightColor
    readonly property color pillSurface: isDark ? Qt.rgba(1, 1, 1, 0.08) : Qt.rgba(0, 0, 0, 0.055)
    readonly property color pillHover: isDark ? Qt.rgba(1, 1, 1, 0.14) : Qt.rgba(0, 0, 0, 0.095)
    readonly property color pillActiveBg: Qt.rgba(accentColor.r, accentColor.g, accentColor.b, isDark ? 0.28 : 0.16)
    readonly property color pillActiveFg: isDark ? Qt.lighter(accentColor, 1.32) : Qt.darker(accentColor, 1.35)
    readonly property color adaptiveBadgeBg: isDark ? Qt.rgba(1, 1, 1, 0.09) : Qt.rgba(1, 1, 1, 0.92)
    readonly property color hairline: isDark ? Qt.rgba(1, 1, 1, 0.12) : Qt.rgba(0, 0, 0, 0.10)

    property string searchQuery: ""
    property int selectedTab: 0 // 0 = All Apps, 1 = Pinned, >= 2 = Category index
    property var activeModel: allAppsModel

    preferredRepresentation: compactRepresentation
    switchWidth: Kirigami.Units.gridUnit * 20
    switchHeight: Kirigami.Units.gridUnit * 20

    Plasmoid.title: "GRID OS Launcher"
    Plasmoid.icon: "start-here-gridos"

    Sessions.SessionManagement { id: session }
    Kicker.ProcessRunner { id: processRunner }
    Kicker.DragHelper { id: dragHelper; dragIconSize: 40 }

    // Native Plasma 6 right-click context menu (Pin to Task Manager / Shelf, Pin to Launcher, Add to Desktop, Edit App)
    ActionMenu {
        id: appContextMenu
        property var targetModel: null
        property int targetIndex: -1
        property string targetFavId: ""

        onActionClicked: function(actionId, actionArgument) {
            if (actionId === "_gridos_toggle_fav") {
                if (targetFavId && rootModel.favoritesModel) {
                    if (rootModel.favoritesModel.isFavorite(targetFavId)) {
                        rootModel.favoritesModel.removeFavorite(targetFavId);
                    } else {
                        rootModel.favoritesModel.addFavorite(targetFavId);
                    }
                }
                return;
            }
            if (targetModel && targetIndex >= 0 && targetModel.trigger) {
                var closeAfter = targetModel.trigger(targetIndex, actionId, actionArgument);
                if (closeAfter) {
                    root.expanded = false;
                }
            }
        }
    }

    function openAppContextMenu(parentItem, itemModel, rowIndex, favId, rawActionList, x, y) {
        var items = [];
        if (favId && rootModel.favoritesModel) {
            var isFav = rootModel.favoritesModel.isFavorite(favId);
            items.push({
                "text": isFav ? "Unpin from Launcher" : "Pin to Launcher",
                "icon": isFav ? "list-remove" : "window-pin",
                "actionId": "_gridos_toggle_fav",
                "actionArgument": null
            });
        }
        if (rawActionList && rawActionList.length > 0) {
            if (items.length > 0) {
                items.push({ "type": "separator" });
            }
            for (var i = 0; i < rawActionList.length; ++i) {
                items.push(rawActionList[i]);
            }
        }
        appContextMenu.targetModel = itemModel;
        appContextMenu.targetIndex = rowIndex;
        appContextMenu.targetFavId = favId || "";
        appContextMenu.openMenu(parentItem, items, x, y);
    }

    // Category Tree Model (localized application categories only — no duplicate Recent/All Apps)
    Kicker.RootModel {
        id: rootModel
        autoPopulate: true
        flat: false
        sorted: Plasmoid.configuration.sortAlphabetical !== false
        showSeparators: false
        appletInterface: root
        showAllApps: false
        showAllAppsCategorized: false
        showTopLevelItems: true
        showRecentApps: false
        showRecentDocs: false
        showPowerSession: false

        Component.onCompleted: {
            favoritesModel.initForClient("org.gridos.launcher.favorites-" + Plasmoid.id);
            if (!Plasmoid.configuration.favoritesPortedToKAstats) {
                if (favoritesModel.count < 1 && Plasmoid.configuration.favoriteApps.length > 0) {
                    favoritesModel.portOldFavorites(Plasmoid.configuration.favoriteApps);
                }
                Plasmoid.configuration.favoritesPortedToKAstats = true;
            }
            root.refreshActiveModel();
        }

        onRefreshed: root.refreshActiveModel()
    }

    // Flat All Apps Model (works identically in every locale)
    Kicker.RootModel {
        id: flatRootModel
        autoPopulate: true
        flat: true
        sorted: Plasmoid.configuration.sortAlphabetical !== false
        showSeparators: false
        appletInterface: root
        showAllApps: true
        showAllAppsCategorized: false
        showTopLevelItems: false
        showRecentApps: false
        showRecentDocs: false
        showPowerSession: false

        onRefreshed: root.refreshActiveModel()
    }

    // Dedicated "Continue" Recent Apps Model
    Kicker.RootModel {
        id: recentRootModel
        autoPopulate: true
        flat: true
        sorted: false
        showSeparators: false
        appletInterface: root
        showAllApps: false
        showAllAppsCategorized: false
        showTopLevelItems: false
        showRecentApps: true
        showRecentDocs: false
        showPowerSession: false
    }

    readonly property var allAppsModel: flatRootModel.count > 0 && flatRootModel.modelForRow(0) ? flatRootModel.modelForRow(0) : flatRootModel
    readonly property var recentAppsModel: recentRootModel.count > 0 && recentRootModel.modelForRow(0) ? recentRootModel.modelForRow(0) : null

    // Live KRunner Search Model (full KRunner or Applications-only when enableKRunner=false)
    Kicker.RunnerModel {
        id: runnerModel
        favoritesModel: rootModel.favoritesModel
        appletInterface: root
        mergeResults: true
        runners: Plasmoid.configuration.enableKRunner !== false ? [] : ["krunner_services"]
        query: root.searchQuery
    }

    function refreshActiveModel() {
        if (selectedTab === 0) {
            activeModel = allAppsModel;
        } else if (selectedTab === 1) {
            activeModel = rootModel.favoritesModel;
        } else {
            var catRow = selectedTab - 2;
            var m = rootModel.modelForRow(catRow);
            activeModel = m ? m : allAppsModel;
        }
    }

    onSelectedTabChanged: refreshActiveModel()

    onExpandedChanged: {
        if (root.expanded) {
            searchQuery = "";
            var defTab = Plasmoid.configuration.defaultTab || 0;
            if (defTab === 0) {
                selectedTab = 0;
            } else if (defTab === 1) {
                selectedTab = 1;
            }
            refreshActiveModel();
            if (fullRepresentationItem && fullRepresentationItem.focusSearch) {
                fullRepresentationItem.focusSearch();
            }
        } else {
            searchQuery = "";
        }
    }

    function maybeCloseAfterLaunch() {
        if (Plasmoid.configuration.closeOnLaunch !== false) {
            root.expanded = false;
        }
    }

    // =========================================================================
    // COMPACT REPRESENTATION: Configurable GRID OS Shelf Launcher Button
    // =========================================================================
    compactRepresentation: Item {
        id: everythingBtn
        Layout.minimumWidth: 38
        Layout.minimumHeight: 38
        Layout.preferredWidth: 40
        Layout.preferredHeight: 40

        readonly property int btnStyle: Plasmoid.configuration.buttonStyle || 0

        Rectangle {
            id: hoverBackdrop
            anchors.centerIn: parent
            width: Math.min(parent.width, parent.height) - 2
            height: width
            radius: Math.round(width / 2)
            color: root.expanded
                   ? root.pillActiveBg
                   : (btnArea.containsMouse ? root.pillHover : "transparent")
            Behavior on color { ColorAnimation { duration: 140 } }

            // Style 0: Authentic GRID OS Everything Concentric Circle
            Rectangle {
                id: outerRing
                visible: everythingBtn.btnStyle === 0
                anchors.centerIn: parent
                width: Math.round(parent.width * 0.56)
                height: width
                radius: Math.round(width / 2)
                color: "transparent"
                border.width: 2
                border.color: root.expanded ? root.accentColor : Kirigami.Theme.textColor
                scale: btnArea.pressed ? 0.88 : 1.0
                Behavior on scale { NumberAnimation { duration: 110; easing.type: Easing.OutCubic } }
                Behavior on border.color { ColorAnimation { duration: 140 } }

                Rectangle {
                    anchors.centerIn: parent
                    width: Math.round(parent.width * (root.expanded ? 0.48 : 0.36))
                    height: width
                    radius: Math.round(width / 2)
                    color: root.expanded ? root.accentColor : Kirigami.Theme.textColor
                    Behavior on width { NumberAnimation { duration: 140; easing.type: Easing.OutCubic } }
                    Behavior on color { ColorAnimation { duration: 140 } }
                }
            }

            // Style 1: Material 9-Dot App Grid
            Grid {
                visible: everythingBtn.btnStyle === 1
                anchors.centerIn: parent
                columns: 3
                spacing: 3
                scale: btnArea.pressed ? 0.88 : 1.0
                Behavior on scale { NumberAnimation { duration: 110; easing.type: Easing.OutCubic } }
                Repeater {
                    model: 9
                    Rectangle {
                        width: 4
                        height: 4
                        radius: 2
                        color: root.expanded ? root.accentColor : Kirigami.Theme.textColor
                    }
                }
            }

            // Style 2: Search Magnifier
            Kirigami.Icon {
                visible: everythingBtn.btnStyle === 2
                anchors.centerIn: parent
                width: 19
                height: 19
                source: "search"
                isMask: true
                color: root.expanded ? root.accentColor : Kirigami.Theme.textColor
                scale: btnArea.pressed ? 0.88 : 1.0
                Behavior on scale { NumberAnimation { duration: 110; easing.type: Easing.OutCubic } }
            }

            // Style 3: Custom Icon Name
            Kirigami.Icon {
                visible: everythingBtn.btnStyle === 3
                anchors.centerIn: parent
                width: 22
                height: 22
                source: Plasmoid.configuration.customIconName || "start-here-gridos"
                scale: btnArea.pressed ? 0.88 : 1.0
                Behavior on scale { NumberAnimation { duration: 110; easing.type: Easing.OutCubic } }
            }
        }

        MouseArea {
            id: btnArea
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: root.expanded = !root.expanded
        }
    }

    // =========================================================================
    // FULL REPRESENTATION: GRID OS Launcher Bubble
    // =========================================================================
    fullRepresentation: Item {
        id: launcherPopup
        readonly property int cfgW: Math.max(520, Plasmoid.configuration.popupWidth || 660)
        readonly property int cfgH: Math.max(460, Plasmoid.configuration.popupHeight || 600)
        implicitWidth: cfgW
        implicitHeight: cfgH
        Layout.minimumWidth: cfgW
        Layout.preferredWidth: cfgW
        Layout.maximumWidth: cfgW
        Layout.minimumHeight: cfgH
        Layout.preferredHeight: cfgH
        Layout.maximumHeight: cfgH

        function focusSearch() {
            searchInput.text = "";
            appGrid.currentIndex = -1;
            searchResults.currentIndex = 0;
            searchInput.forceActiveFocus();
        }

        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 18
            spacing: 12

            // 1. GRID OS Material You Pill Search Bar
            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 46
                radius: 23
                color: root.pillSurface
                border.width: searchInput.activeFocus ? 2 : 1
                border.color: searchInput.activeFocus ? root.accentColor : root.hairline

                RowLayout {
                    anchors.fill: parent
                    anchors.leftMargin: 16
                    anchors.rightMargin: 12
                    spacing: 10

                    Kirigami.Icon {
                        source: "search"
                        Layout.preferredWidth: 20
                        Layout.preferredHeight: 20
                        isMask: true
                        color: searchInput.activeFocus ? root.accentColor : Kirigami.Theme.disabledTextColor
                    }

                    QQC2.TextField {
                        id: searchInput
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        placeholderText: Plasmoid.configuration.searchPlaceholder || "Search your apps, files, and more..."
                        font.pixelSize: 14
                        color: Kirigami.Theme.textColor
                        placeholderTextColor: Kirigami.Theme.disabledTextColor
                        background: Item {}
                        verticalAlignment: Text.AlignVCenter
                        onTextChanged: {
                            root.searchQuery = text.trim();
                            searchResults.currentIndex = 0;
                        }

                        Keys.onEscapePressed: {
                            if (text.length > 0) {
                                text = "";
                            } else {
                                root.expanded = false;
                            }
                        }
                        Keys.onDownPressed: {
                            if (root.searchQuery.length > 0) {
                                if (searchResults.count > 0) {
                                    searchResults.currentIndex = 0;
                                    searchResults.forceActiveFocus();
                                }
                            } else if (appGrid.count > 0) {
                                appGrid.currentIndex = 0;
                                appGrid.forceActiveFocus();
                            }
                        }
                        function activateTop() {
                            if (root.searchQuery.length > 0 && searchResults.model && searchResults.count > 0) {
                                var idx = Math.max(0, searchResults.currentIndex);
                                searchResults.model.trigger(idx, "", null);
                                root.maybeCloseAfterLaunch();
                            } else if (appGrid.model && appGrid.count > 0) {
                                appGrid.model.trigger(Math.max(0, appGrid.currentIndex), "", null);
                                root.maybeCloseAfterLaunch();
                            }
                        }
                        Keys.onReturnPressed: activateTop()
                        Keys.onEnterPressed: activateTop()
                    }

                    QQC2.ToolButton {
                        visible: searchInput.text.length > 0
                        icon.name: "window-close"
                        Layout.preferredWidth: 28
                        Layout.preferredHeight: 28
                        onClicked: {
                            searchInput.text = "";
                            searchInput.forceActiveFocus();
                        }
                    }
                }
            }

            // 2. GRID OS "Continue" Recent Apps Strip (Browse Mode)
            ColumnLayout {
                Layout.fillWidth: true
                spacing: 6
                visible: root.searchQuery.length === 0
                         && Plasmoid.configuration.showRecentApps
                         && root.recentAppsModel !== null
                         && recentRepeater.count > 0

                Text {
                    text: "Continue where you left off"
                    font.pixelSize: 11
                    font.weight: Font.DemiBold
                    color: Kirigami.Theme.disabledTextColor
                    Layout.leftMargin: 4
                }

                Flickable {
                    id: recentFlick
                    Layout.fillWidth: true
                    Layout.preferredHeight: 38
                    contentWidth: recentRow.implicitWidth
                    contentHeight: 38
                    clip: true

                    Row {
                        id: recentRow
                        spacing: 8
                        height: 38

                        Repeater {
                            id: recentRepeater
                            model: root.recentAppsModel
                            delegate: Rectangle {
                                id: recentChip
                                visible: index < Math.max(3, Plasmoid.configuration.maxRecentApps || 6)
                                height: 36
                                width: visible ? Math.min(168, chipContent.implicitWidth + 22) : 0
                                radius: 18
                                color: rma.pressed ? root.pillActiveBg : (rma.containsMouse ? root.pillHover : root.pillSurface)
                                border.width: 1
                                border.color: root.hairline
                                Behavior on color { ColorAnimation { duration: 110 } }

                                RowLayout {
                                    id: chipContent
                                    anchors.fill: parent
                                    anchors.leftMargin: 8
                                    anchors.rightMargin: 12
                                    spacing: 8

                                    Kirigami.Icon {
                                        source: model.decoration || "application-x-executable"
                                        Layout.preferredWidth: 22
                                        Layout.preferredHeight: 22
                                        smooth: true
                                    }

                                    Text {
                                        Layout.fillWidth: true
                                        text: model.display || ""
                                        elide: Text.ElideRight
                                        font.pixelSize: 12
                                        font.weight: Font.Medium
                                        color: Kirigami.Theme.textColor
                                    }
                                }

                                MouseArea {
                                    id: rma
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    acceptedButtons: Qt.LeftButton | Qt.RightButton
                                    cursorShape: Qt.PointingHandCursor
                                    onPressed: function(mouse) {
                                        if (mouse.button === Qt.RightButton) {
                                            var acts = ("hasActionList" in model && model.hasActionList) ? model.actionList : [];
                                            root.openAppContextMenu(recentChip, root.recentAppsModel, index, model.favoriteId || "", acts, mouse.x, mouse.y);
                                        }
                                    }
                                    onClicked: function(mouse) {
                                        if (mouse.button === Qt.LeftButton && root.recentAppsModel && root.recentAppsModel.trigger) {
                                            root.recentAppsModel.trigger(index, "", null);
                                            root.maybeCloseAfterLaunch();
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }

            // 3. GRID OS Category Filter Pills (smooth mouse-wheel horizontal scroll, locale-independent)
            Flickable {
                id: catFlick
                Layout.fillWidth: true
                Layout.preferredHeight: 34
                visible: root.searchQuery.length === 0 && Plasmoid.configuration.showCategories !== false
                contentWidth: tabRow.implicitWidth
                contentHeight: 34
                clip: true

                WheelHandler {
                    onWheel: function(event) {
                        var delta = event.angleDelta.y !== 0 ? event.angleDelta.y : event.angleDelta.x;
                        var maxX = Math.max(0, catFlick.contentWidth - catFlick.width);
                        catFlick.contentX = Math.max(0, Math.min(maxX, catFlick.contentX - delta * 0.6));
                    }
                }

                Row {
                    id: tabRow
                    spacing: 8
                    height: 34

                    component FilterPill: Rectangle {
                        id: pill
                        property string text: ""
                        property bool active: false
                        signal clicked()
                        height: 32
                        width: pillText.implicitWidth + 24
                        radius: 16
                        color: pill.active ? root.pillActiveBg : (ma.containsMouse ? root.pillHover : root.pillSurface)
                        Behavior on color { ColorAnimation { duration: 120 } }

                        Text {
                            id: pillText
                            anchors.centerIn: parent
                            text: pill.text
                            font.pixelSize: 12
                            font.weight: pill.active ? Font.DemiBold : Font.Medium
                            color: pill.active ? root.pillActiveFg : Kirigami.Theme.textColor
                        }
                        MouseArea {
                            id: ma
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: pill.clicked()
                        }
                    }

                    FilterPill {
                        text: "All Apps"
                        active: root.selectedTab === 0
                        onClicked: { root.selectedTab = 0; appGrid.currentIndex = -1; }
                    }
                    FilterPill {
                        text: "Pinned"
                        active: root.selectedTab === 1
                        onClicked: { root.selectedTab = 1; appGrid.currentIndex = -1; }
                    }
                    Repeater {
                        model: rootModel
                        delegate: FilterPill {
                            visible: (model.display || "").length > 0
                            text: model.display || ""
                            active: root.selectedTab === (index + 2)
                            onClicked: { root.selectedTab = index + 2; appGrid.currentIndex = -1; }
                        }
                    }
                }
            }

            // 4A. GRID OS Circular App Grid (Browse Mode + Full Arrow/Enter Keyboard Navigation)
            GridView {
                id: appGrid
                Layout.fillWidth: true
                Layout.fillHeight: true
                visible: root.searchQuery.length === 0
                clip: true
                model: root.activeModel
                keyNavigationEnabled: true
                keyNavigationWraps: false
                currentIndex: -1

                readonly property int cols: Math.max(4, Plasmoid.configuration.gridColumns || 5)
                readonly property int badgeSize: Math.max(36, Plasmoid.configuration.iconSize || 48)
                readonly property int labelLines: Math.max(1, Math.min(2, Plasmoid.configuration.labelLines || 1))
                cellWidth: Math.floor(width / cols)
                cellHeight: badgeSize + (labelLines > 1 ? 62 : 48)

                Keys.onUpPressed: function(event) {
                    if (currentIndex < cols) {
                        currentIndex = -1;
                        searchInput.forceActiveFocus();
                        event.accepted = true;
                    } else {
                        moveCurrentIndexUp();
                        event.accepted = true;
                    }
                }
                function launchCurrent() {
                    if (currentIndex >= 0 && model && model.trigger) {
                        model.trigger(currentIndex, "", null);
                        root.maybeCloseAfterLaunch();
                    }
                }
                Keys.onReturnPressed: launchCurrent()
                Keys.onEnterPressed: launchCurrent()
                Keys.onEscapePressed: root.expanded = false
                Keys.onPressed: function(event) {
                    // Typing anywhere in the grid jumps smoothly to instant search!
                    if (event.text && event.text.length === 1 && event.key !== Qt.Key_Return && event.key !== Qt.Key_Enter && event.key !== Qt.Key_Escape && event.key !== Qt.Key_Space && !(event.modifiers & (Qt.ControlModifier | Qt.AltModifier | Qt.MetaModifier))) {
                        searchInput.text = event.text;
                        searchInput.forceActiveFocus();
                        event.accepted = true;
                    }
                }

                QQC2.ScrollBar.vertical: QQC2.ScrollBar {
                    policy: QQC2.ScrollBar.AsNeeded
                }

                delegate: Item {
                    width: appGrid.cellWidth
                    height: appGrid.cellHeight

                    readonly property bool isKeySelected: appGrid.activeFocus && GridView.isCurrentItem

                    Rectangle {
                        id: tileBg
                        anchors.fill: parent
                        anchors.margins: 4
                        radius: 16
                        color: tileMouse.pressed
                               ? root.pillActiveBg
                               : (isKeySelected ? root.pillActiveBg : (tileMouse.containsMouse ? root.pillHover : "transparent"))
                        border.width: isKeySelected ? 2 : 0
                        border.color: root.accentColor
                        Behavior on color { ColorAnimation { duration: 110 } }

                        ColumnLayout {
                            anchors.centerIn: parent
                            width: parent.width - 10
                            spacing: 6

                            // GRID OS Adaptive Circular Icon Container
                            Rectangle {
                                Layout.alignment: Qt.AlignHCenter
                                Layout.preferredWidth: appGrid.badgeSize
                                Layout.preferredHeight: appGrid.badgeSize
                                radius: Math.round(appGrid.badgeSize / 2)
                                color: Plasmoid.configuration.adaptiveCircles ? root.adaptiveBadgeBg : "transparent"
                                border.width: Plasmoid.configuration.adaptiveCircles ? 1 : 0
                                border.color: root.hairline
                                scale: (tileMouse.containsMouse || isKeySelected) ? 1.06 : 1.0
                                Behavior on scale { NumberAnimation { duration: 120; easing.type: Easing.OutCubic } }

                                Kirigami.Icon {
                                    anchors.centerIn: parent
                                    width: Plasmoid.configuration.adaptiveCircles ? Math.round(appGrid.badgeSize * 0.71) : Math.round(appGrid.badgeSize * 0.90)
                                    height: width
                                    source: model.decoration || "application-x-executable"
                                    smooth: true
                                }
                            }

                            Text {
                                Layout.fillWidth: true
                                text: model.display || ""
                                horizontalAlignment: Text.AlignHCenter
                                wrapMode: appGrid.labelLines > 1 ? Text.Wrap : Text.NoWrap
                                elide: Text.ElideRight
                                maximumLineCount: appGrid.labelLines
                                font.pixelSize: 12
                                color: Kirigami.Theme.textColor
                            }
                        }

                        MouseArea {
                            id: tileMouse
                            anchors.fill: parent
                            hoverEnabled: true
                            acceptedButtons: Qt.LeftButton | Qt.RightButton
                            cursorShape: Qt.PointingHandCursor
                            property real pressX: 0
                            property real pressY: 0
                            property bool dragged: false

                            onPressed: function(mouse) {
                                dragged = false;
                                if (mouse.button === Qt.LeftButton) {
                                    pressX = mouse.x;
                                    pressY = mouse.y;
                                } else if (mouse.button === Qt.RightButton) {
                                    var acts = ("hasActionList" in model && model.hasActionList) ? model.actionList : [];
                                    root.openAppContextMenu(tileBg, appGrid.model, index, model.favoriteId || "", acts, mouse.x, mouse.y);
                                }
                            }

                            onPositionChanged: function(mouse) {
                                if ((mouse.buttons & Qt.LeftButton) && !dragged) {
                                    var dx = mouse.x - pressX;
                                    var dy = mouse.y - pressY;
                                    if (dx * dx + dy * dy > 64 && model.url) {
                                        dragged = true;
                                        dragHelper.startDrag(root, model.url, model.decoration);
                                    }
                                }
                            }

                            onClicked: function(mouse) {
                                if (mouse.button === Qt.LeftButton && !dragged) {
                                    if (appGrid.model && appGrid.model.trigger) {
                                        appGrid.model.trigger(index, "", null);
                                        root.maybeCloseAfterLaunch();
                                    }
                                }
                            }
                        }
                    }
                }
            }

            // 4B. Live KRunner Search Results List (Search Mode + Keyboard Navigation)
            ListView {
                id: searchResults
                Layout.fillWidth: true
                Layout.fillHeight: true
                visible: root.searchQuery.length > 0
                clip: true
                spacing: 4
                keyNavigationEnabled: true
                currentIndex: 0
                model: runnerModel.count > 0 ? runnerModel.modelForRow(0) : null

                Keys.onUpPressed: function(event) {
                    if (currentIndex <= 0) {
                        searchInput.forceActiveFocus();
                        event.accepted = true;
                    } else {
                        decrementCurrentIndex();
                        event.accepted = true;
                    }
                }
                function launchCurrent() {
                    if (currentIndex >= 0 && model && model.trigger) {
                        model.trigger(currentIndex, "", null);
                        root.maybeCloseAfterLaunch();
                    }
                }
                Keys.onReturnPressed: launchCurrent()
                Keys.onEnterPressed: launchCurrent()
                Keys.onEscapePressed: {
                    searchInput.text = "";
                    searchInput.forceActiveFocus();
                }

                QQC2.ScrollBar.vertical: QQC2.ScrollBar {
                    policy: QQC2.ScrollBar.AsNeeded
                }

                delegate: Rectangle {
                    readonly property bool isCurrent: ListView.isCurrentItem
                    width: searchResults.width
                    height: 52
                    radius: 14
                    color: resMa.pressed
                           ? root.pillActiveBg
                           : (isCurrent ? root.pillActiveBg : (resMa.containsMouse ? root.pillHover : "transparent"))
                    border.width: (searchResults.activeFocus && isCurrent) ? 1 : 0
                    border.color: root.accentColor

                    RowLayout {
                        anchors.fill: parent
                        anchors.leftMargin: 12
                        anchors.rightMargin: 12
                        spacing: 12

                        Kirigami.Icon {
                            source: model.decoration || "search"
                            Layout.preferredWidth: 32
                            Layout.preferredHeight: 32
                        }

                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 1

                            Text {
                                Layout.fillWidth: true
                                text: model.display || ""
                                elide: Text.ElideRight
                                font.pixelSize: 14
                                font.weight: Font.Medium
                                color: Kirigami.Theme.textColor
                            }
                            Text {
                                Layout.fillWidth: true
                                text: model.description || ""
                                visible: text.length > 0
                                elide: Text.ElideRight
                                font.pixelSize: 12
                                color: Kirigami.Theme.disabledTextColor
                            }
                        }
                    }

                    MouseArea {
                        id: resMa
                        anchors.fill: parent
                        hoverEnabled: true
                        acceptedButtons: Qt.LeftButton | Qt.RightButton
                        cursorShape: Qt.PointingHandCursor
                        onEntered: searchResults.currentIndex = index
                        onPressed: function(mouse) {
                            if (mouse.button === Qt.RightButton) {
                                var acts = ("hasActionList" in model && model.hasActionList) ? model.actionList : [];
                                root.openAppContextMenu(parent, searchResults.model, index, model.favoriteId || "", acts, mouse.x, mouse.y);
                            }
                        }
                        onClicked: function(mouse) {
                            if (mouse.button === Qt.LeftButton) {
                                if (searchResults.model && searchResults.model.trigger) {
                                    searchResults.model.trigger(index, "", null);
                                    root.maybeCloseAfterLaunch();
                                }
                            }
                        }
                    }
                }

                Text {
                    anchors.centerIn: parent
                    visible: searchResults.count === 0
                    text: "No results for \"" + root.searchQuery + "\""
                    font.pixelSize: 14
                    color: Kirigami.Theme.disabledTextColor
                }
            }

            // 5. Subtle Footer Divider + GRID OS Quick Power Bar
            Rectangle {
                visible: Plasmoid.configuration.showFooter !== false
                Layout.fillWidth: true
                Layout.preferredHeight: 1
                color: root.hairline
            }

            RowLayout {
                visible: Plasmoid.configuration.showFooter !== false
                Layout.fillWidth: true
                spacing: 8

                Text {
                    text: root.searchQuery.length === 0
                          ? "Arrows + Enter to launch · Right-click or drag to pin to Shelf"
                          : "Enter to open · Up/Down to navigate · Esc to clear"
                    font.pixelSize: 11
                    color: Kirigami.Theme.disabledTextColor
                    Layout.fillWidth: true
                }

                component FooterIconBtn: Rectangle {
                    id: footerBtn
                    property string iconName: ""
                    property string tip: ""
                    signal triggered()
                    width: 34
                    height: 34
                    radius: 17
                    color: fma.pressed ? root.pillActiveBg : (fma.containsMouse ? root.pillHover : root.pillSurface)

                    Kirigami.Icon {
                        anchors.centerIn: parent
                        width: 18
                        height: 18
                        source: footerBtn.iconName
                    }

                    QQC2.ToolTip.visible: fma.containsMouse
                    QQC2.ToolTip.text: footerBtn.tip
                    QQC2.ToolTip.delay: 400

                    MouseArea {
                        id: fma
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: footerBtn.triggered()
                    }
                }

                FooterIconBtn {
                    iconName: "system-lock-screen"
                    tip: "Lock screen"
                    visible: session.canLock
                    onTriggered: { root.expanded = false; session.lock(); }
                }
                FooterIconBtn {
                    iconName: "system-suspend"
                    tip: "Sleep"
                    visible: session.canSuspend
                    onTriggered: { root.expanded = false; session.suspend(); }
                }
                FooterIconBtn {
                    iconName: "system-reboot"
                    tip: "Restart"
                    visible: session.canReboot
                    onTriggered: { root.expanded = false; session.requestReboot(); }
                }
                FooterIconBtn {
                    iconName: "system-shutdown"
                    tip: "Shut down"
                    visible: session.canShutdown
                    onTriggered: { root.expanded = false; session.requestShutdown(); }
                }
            }
        }
    }
}
