import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import QtCore
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PlasmaComponents3
import org.kde.plasma.plasma5support as Plasma5Support
import org.kde.plasma.private.kicker as Kicker
import org.kde.plasma.private.sessions as Sessions
import org.kde.coreaddons as KCoreAddons
import org.kde.kirigami as Kirigami

PlasmoidItem {
    id: root

    // Adaptive GRID OS Material You palette synced dynamically to KDE's active accent
    readonly property bool isDark: Kirigami.Theme.backgroundColor.hslLightness < 0.5
    readonly property color accentColor: Kirigami.Theme.highlightColor
    readonly property color accentFg: accentColor.hslLightness > 0.58 ? "#202124" : "#ffffff"
    readonly property color pillSurface: isDark ? Qt.rgba(1, 1, 1, 0.075) : Qt.rgba(0, 0, 0, 0.052)
    readonly property color pillHover: isDark ? Qt.rgba(1, 1, 1, 0.135) : Qt.rgba(0, 0, 0, 0.095)
    readonly property color pillActiveBg: Qt.rgba(accentColor.r, accentColor.g, accentColor.b, isDark ? 0.26 : 0.15)
    readonly property color pillActiveFg: isDark ? Qt.lighter(accentColor, 1.32) : Qt.darker(accentColor, 1.35)
    readonly property color cardSurface: isDark ? Qt.rgba(1, 1, 1, 0.045) : Qt.rgba(0, 0, 0, 0.030)
    readonly property color adaptiveBadgeBg: isDark ? Qt.rgba(1, 1, 1, 0.09) : Qt.rgba(1, 1, 1, 0.92)
    readonly property color hairline: isDark ? Qt.rgba(1, 1, 1, 0.11) : Qt.rgba(0, 0, 0, 0.095)
    readonly property color dangerHover: isDark ? Qt.rgba(0.95, 0.45, 0.43, 0.24) : Qt.rgba(0.85, 0.19, 0.15, 0.16)
    readonly property color dangerFg: isDark ? "#f28b82" : "#c5221f"

    property string searchQuery: ""
    property int selectedTab: 0          // 0 = All Apps, 1 = Pinned, 2 = Recent Files, >= 3 = Category (selectedTab - 3)
    property int continueMode: 0         // 0 = Recent Apps, 1 = Recent Files
    property int favVersion: 0           // Bumped whenever favorites change for instant pin indicator refresh
    property var activeModel: allAppsModel

    // Resolved badge style (backward-compatible with adaptiveCircles bool)
    readonly property int resolvedBadgeStyle: {
        if (Plasmoid.configuration.adaptiveCircles === false) return 2;
        var st = Plasmoid.configuration.iconBadgeStyle;
        return (st === 0 || st === 1 || st === 2) ? st : 0;
    }

    preferredRepresentation: compactRepresentation
    switchWidth: Kirigami.Units.gridUnit * 20
    switchHeight: Kirigami.Units.gridUnit * 20

    Plasmoid.title: "GRID OS Launcher"
    Plasmoid.icon: "start-here-gridos"

    Sessions.SessionManagement { id: session }
    Kicker.ProcessRunner { id: processRunner }
    Kicker.DragHelper { id: dragHelper; dragIconSize: 40 }
    KCoreAddons.KUser { id: currentUser }

    Plasma5Support.DataSource {
        id: launcherExec
        engine: "executable"
        connectedSources: []
        onNewData: function(sourceName) { disconnectSource(sourceName); }
        function run(cmd) { connectSource(cmd); }
    }

    // Web search engines for instant search fallback (Ctrl+Enter or bottom card)
    readonly property var webEngines: [
        { name: "Google",     url: "https://www.google.com/search?q=" },
        { name: "DuckDuckGo", url: "https://duckduckgo.com/?q=" },
        { name: "Brave",      url: "https://search.brave.com/search?q=" },
        { name: "Startpage",  url: "https://www.startpage.com/sp/search?query=" },
        { name: "Kagi",       url: "https://kagi.com/search?q=" }
    ]

    function currentWebEngine() {
        var idx = Plasmoid.configuration.webSearchEngine || 0;
        if (idx < 0 || idx >= webEngines.length) idx = 0;
        return webEngines[idx];
    }

    function openWebSearch(query) {
        var q = String(query || "").trim();
        if (q.length === 0) return;
        var eng = currentWebEngine();
        Qt.openUrlExternally(eng.url + encodeURIComponent(q));
        root.maybeCloseAfterLaunch();
    }

    function isAppPinned(favId) {
        var _trigger = root.favVersion;
        if (!favId || !rootModel.favoritesModel) return false;
        return rootModel.favoritesModel.isFavorite(favId);
    }

    function toggleAppPinned(favId) {
        if (!favId || !rootModel.favoritesModel) return;
        if (rootModel.favoritesModel.isFavorite(favId)) {
            rootModel.favoritesModel.removeFavorite(favId);
        } else {
            rootModel.favoritesModel.addFavorite(favId);
        }
        root.favVersion += 1;
    }

    // Native Plasma 6 right-click context menu
    ActionMenu {
        id: appContextMenu
        property var targetModel: null
        property int targetIndex: -1
        property string targetFavId: ""

        onActionClicked: function(actionId, actionArgument) {
            if (actionId === "_gridos_toggle_fav") {
                root.toggleAppPinned(targetFavId);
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

    // Category Tree Model (localized application categories + KAStats favorites)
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

        onRefreshed: {
            root.favVersion += 1;
            root.refreshActiveModel();
        }
    }

    // Flat All Apps Model (locale-independent)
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

    // Native Recent / Most-Used Apps Model
    Kicker.RecentUsageModel {
        id: recentAppsUsageModel
        shownItems: Kicker.RecentUsageModel.OnlyApps
        ordering: (Plasmoid.configuration.recentOrdering === 1)
                  ? Kicker.RecentUsageModel.Popular
                  : Kicker.RecentUsageModel.Recent
    }

    // Native Recent Documents / Files Model
    Kicker.RecentUsageModel {
        id: recentFilesUsageModel
        shownItems: Kicker.RecentUsageModel.OnlyDocs
        ordering: Kicker.RecentUsageModel.Recent
    }

    readonly property var allAppsModel: flatRootModel.count > 0 && flatRootModel.modelForRow(0) ? flatRootModel.modelForRow(0) : flatRootModel
    readonly property int pinnedCount: rootModel.favoritesModel ? rootModel.favoritesModel.count : 0
    readonly property bool hasRecentFiles: Plasmoid.configuration.showRecentFiles !== false && recentFilesUsageModel.count > 0

    // Live KRunner Search Model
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
        } else if (selectedTab === 2) {
            activeModel = recentFilesUsageModel;
        } else {
            var catRow = selectedTab - 3;
            var m = rootModel.modelForRow(catRow);
            activeModel = m ? m : allAppsModel;
        }
    }

    function cycleTab(step) {
        var tabs = [0, 1];
        if (root.hasRecentFiles) tabs.push(2);
        for (var i = 0; i < rootModel.count; ++i) {
            tabs.push(i + 3);
        }
        var curPos = tabs.indexOf(root.selectedTab);
        if (curPos < 0) curPos = 0;
        var nextPos = (curPos + step + tabs.length) % tabs.length;
        root.selectedTab = tabs[nextPos];
    }

    onSelectedTabChanged: refreshActiveModel()

    onExpandedChanged: {
        if (root.expanded) {
            searchQuery = "";
            continueMode = 0;
            var defTab = Plasmoid.configuration.defaultTab || 0;
            if (defTab === 0) {
                selectedTab = 0;
            } else if (defTab === 1) {
                selectedTab = 1;
            }
            if (selectedTab === 2 && !root.hasRecentFiles) {
                selectedTab = 0;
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
    // COMPACT REPRESENTATION: Configurable GRID OS Shelf Launcher Button (5 Styles)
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
                source: "edit-find-symbolic"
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

            // Style 4: GRID OS 2x2 Material You Emblem
            Grid {
                visible: everythingBtn.btnStyle === 4
                anchors.centerIn: parent
                columns: 2
                spacing: 3
                scale: btnArea.pressed ? 0.88 : 1.0
                Behavior on scale { NumberAnimation { duration: 110; easing.type: Easing.OutCubic } }

                Rectangle {
                    width: 9; height: 9; radius: 3
                    color: root.accentColor
                }
                Rectangle {
                    width: 9; height: 9; radius: 3
                    color: root.expanded ? root.pillActiveFg : Kirigami.Theme.textColor
                    opacity: root.expanded ? 0.85 : 0.42
                }
                Rectangle {
                    width: 9; height: 9; radius: 3
                    color: root.expanded ? root.pillActiveFg : Kirigami.Theme.textColor
                    opacity: root.expanded ? 0.85 : 0.42
                }
                Rectangle {
                    width: 9; height: 9; radius: 3
                    color: root.accentColor
                    Rectangle {
                        anchors.centerIn: parent
                        width: 3.5; height: 3.5; radius: 1.75
                        color: root.accentFg
                    }
                }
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
    // FULL REPRESENTATION: Upgraded GRID OS Material You Launcher Bubble
    // =========================================================================
    fullRepresentation: Item {
        id: launcherPopup
        readonly property int cfgW: Math.max(520, Plasmoid.configuration.popupWidth || 680)
        readonly property int cfgH: Math.max(460, Plasmoid.configuration.popupHeight || 620)
        readonly property bool isListView: (Plasmoid.configuration.viewMode || 0) === 1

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
            appList.currentIndex = -1;
            searchResults.currentIndex = 0;
            searchInput.forceActiveFocus();
        }

        function badgeRadius(size) {
            if (root.resolvedBadgeStyle === 0) return Math.round(size / 2);
            if (root.resolvedBadgeStyle === 1) return Math.round(size * 0.28);
            return 0;
        }

        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 18
            spacing: 11

            // =================================================================
            // 1. Elevated Material You Pill Search Bar + Inline View & Settings Controls
            // =================================================================
            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 46
                radius: 23
                color: root.pillSurface
                border.width: searchInput.activeFocus ? 2 : 1
                border.color: searchInput.activeFocus ? root.accentColor : root.hairline
                Behavior on border.color { ColorAnimation { duration: 130 } }

                RowLayout {
                    anchors.fill: parent
                    anchors.leftMargin: 16
                    anchors.rightMargin: 8
                    spacing: 8

                    Kirigami.Icon {
                        source: "edit-find-symbolic"
                        Layout.preferredWidth: 18
                        Layout.preferredHeight: 18
                        isMask: true
                        color: searchInput.activeFocus ? root.accentColor : Kirigami.Theme.disabledTextColor
                    }

                    QQC2.TextField {
                        id: searchInput
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        placeholderText: Plasmoid.configuration.searchPlaceholder || "Search apps, files, math, or the web..."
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
                        Keys.onTabPressed: function(event) {
                            if (root.searchQuery.length === 0) {
                                root.cycleTab(1);
                                appGrid.currentIndex = -1;
                                appList.currentIndex = -1;
                                event.accepted = true;
                            }
                        }
                        Keys.onBacktabPressed: function(event) {
                            if (root.searchQuery.length === 0) {
                                root.cycleTab(-1);
                                appGrid.currentIndex = -1;
                                appList.currentIndex = -1;
                                event.accepted = true;
                            }
                        }
                        Keys.onDownPressed: {
                            if (root.searchQuery.length > 0) {
                                if (searchResults.count > 0) {
                                    searchResults.currentIndex = 0;
                                    searchResults.forceActiveFocus();
                                }
                            } else if (launcherPopup.isListView && appList.count > 0) {
                                appList.currentIndex = 0;
                                appList.forceActiveFocus();
                            } else if (appGrid.count > 0) {
                                appGrid.currentIndex = 0;
                                appGrid.forceActiveFocus();
                            }
                        }
                        function activateTop(ctrlHeld) {
                            if (root.searchQuery.length > 0) {
                                if (ctrlHeld && Plasmoid.configuration.enableWebSearch !== false) {
                                    root.openWebSearch(root.searchQuery);
                                    return;
                                }
                                if (searchResults.model && searchResults.count > 0) {
                                    var idx = Math.max(0, searchResults.currentIndex);
                                    searchResults.model.trigger(idx, "", null);
                                    root.maybeCloseAfterLaunch();
                                } else if (Plasmoid.configuration.enableWebSearch !== false) {
                                    root.openWebSearch(root.searchQuery);
                                }
                            } else if (launcherPopup.isListView && appList.model && appList.count > 0) {
                                appList.model.trigger(Math.max(0, appList.currentIndex), "", null);
                                root.maybeCloseAfterLaunch();
                            } else if (appGrid.model && appGrid.count > 0) {
                                appGrid.model.trigger(Math.max(0, appGrid.currentIndex), "", null);
                                root.maybeCloseAfterLaunch();
                            }
                        }
                        Keys.onReturnPressed: function(event) { activateTop(Boolean(event.modifiers & Qt.ControlModifier)); }
                        Keys.onEnterPressed: function(event) { activateTop(Boolean(event.modifiers & Qt.ControlModifier)); }
                    }

                    // Clear Search Circular Pill
                    Rectangle {
                        visible: searchInput.text.length > 0
                        Layout.preferredWidth: 28
                        Layout.preferredHeight: 28
                        radius: 14
                        color: clearBtnMa.containsMouse ? root.pillHover : "transparent"

                        Kirigami.Icon {
                            anchors.centerIn: parent
                            width: 14
                            height: 14
                            source: "window-close"
                            isMask: true
                            color: Kirigami.Theme.disabledTextColor
                        }

                        MouseArea {
                            id: clearBtnMa
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                searchInput.text = "";
                                searchInput.forceActiveFocus();
                            }
                        }
                    }

                    // Subtle inline divider before view/settings pills
                    Rectangle {
                        visible: root.searchQuery.length === 0
                        Layout.preferredWidth: 1
                        Layout.preferredHeight: 20
                        color: root.hairline
                    }

                    // Grid / List View Switcher Pill
                    Rectangle {
                        visible: root.searchQuery.length === 0
                        Layout.preferredWidth: 32
                        Layout.preferredHeight: 32
                        radius: 16
                        color: viewToggleMa.pressed ? root.pillActiveBg : (viewToggleMa.containsMouse ? root.pillHover : "transparent")
                        Behavior on color { ColorAnimation { duration: 110 } }

                        Kirigami.Icon {
                            anchors.centerIn: parent
                            width: 16
                            height: 16
                            source: launcherPopup.isListView ? "view-grid-symbolic" : "view-list-details-symbolic"
                            isMask: true
                            color: viewToggleMa.containsMouse ? root.accentColor : Kirigami.Theme.disabledTextColor
                        }

                        QQC2.ToolTip.visible: viewToggleMa.containsMouse
                        QQC2.ToolTip.text: launcherPopup.isListView ? "Switch to App Grid" : "Switch to Detailed List"
                        QQC2.ToolTip.delay: 350

                        MouseArea {
                            id: viewToggleMa
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                Plasmoid.configuration.viewMode = launcherPopup.isListView ? 0 : 1;
                            }
                        }
                    }

                    // Quick Launcher Settings Gear Pill
                    Rectangle {
                        Layout.preferredWidth: 32
                        Layout.preferredHeight: 32
                        radius: 16
                        color: cfgBtnMa.pressed ? root.pillActiveBg : (cfgBtnMa.containsMouse ? root.pillHover : "transparent")
                        Behavior on color { ColorAnimation { duration: 110 } }

                        Kirigami.Icon {
                            anchors.centerIn: parent
                            width: 16
                            height: 16
                            source: "configure-symbolic"
                            isMask: true
                            color: cfgBtnMa.containsMouse ? root.accentColor : Kirigami.Theme.disabledTextColor
                        }

                        QQC2.ToolTip.visible: cfgBtnMa.containsMouse
                        QQC2.ToolTip.text: "GRID OS Launcher Settings"
                        QQC2.ToolTip.delay: 350

                        MouseArea {
                            id: cfgBtnMa
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                var act = Plasmoid.internalAction("configure");
                                if (act) act.trigger();
                            }
                        }
                    }
                }
            }

            // =================================================================
            // 2. Smart "Continue" Strip (Recent / Most-Used Apps + Recent Files Switcher)
            // =================================================================
            ColumnLayout {
                Layout.fillWidth: true
                spacing: 6
                visible: root.searchQuery.length === 0
                         && Plasmoid.configuration.showRecentApps !== false
                         && (recentAppsUsageModel.count > 0 || root.hasRecentFiles)

                RowLayout {
                    Layout.fillWidth: true
                    Layout.leftMargin: 4
                    Layout.rightMargin: 2

                    Text {
                        Layout.fillWidth: true
                        text: root.continueMode === 1
                              ? "Recent files"
                              : ((Plasmoid.configuration.recentOrdering === 1) ? "Frequently used" : "Continue where you left off")
                        font.pixelSize: 11
                        font.weight: Font.DemiBold
                        color: Kirigami.Theme.disabledTextColor
                    }

                    // Compact Apps | Files toggle pill when recent files are available
                    Rectangle {
                        visible: root.hasRecentFiles && recentAppsUsageModel.count > 0
                        height: 22
                        width: contSwitchRow.implicitWidth + 4
                        radius: 11
                        color: root.pillSurface
                        border.width: 1
                        border.color: root.hairline

                        Row {
                            id: contSwitchRow
                            anchors.centerIn: parent
                            spacing: 2

                            Repeater {
                                model: ["Apps", "Files"]
                                delegate: Rectangle {
                                    readonly property bool active: root.continueMode === index
                                    height: 18
                                    width: csTxt.implicitWidth + 12
                                    radius: 9
                                    color: active ? root.pillActiveBg : "transparent"

                                    Text {
                                        id: csTxt
                                        anchors.centerIn: parent
                                        text: modelData
                                        font.pixelSize: 10
                                        font.weight: active ? Font.DemiBold : Font.Medium
                                        color: active ? root.pillActiveFg : Kirigami.Theme.disabledTextColor
                                    }

                                    MouseArea {
                                        anchors.fill: parent
                                        cursorShape: Qt.PointingHandCursor
                                        onClicked: root.continueMode = index
                                    }
                                }
                            }
                        }
                    }
                }

                Item {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 38

                    Flickable {
                        id: recentFlick
                        anchors.fill: parent
                        contentWidth: recentRow.implicitWidth
                        contentHeight: 38
                        clip: true

                        WheelHandler {
                            onWheel: function(event) {
                                var delta = event.angleDelta.y !== 0 ? event.angleDelta.y : event.angleDelta.x;
                                var maxX = Math.max(0, recentFlick.contentWidth - recentFlick.width);
                                recentFlick.contentX = Math.max(0, Math.min(maxX, recentFlick.contentX - delta * 0.6));
                            }
                        }

                        Row {
                            id: recentRow
                            spacing: 8
                            height: 38

                            Repeater {
                                id: recentRepeater
                                model: (root.continueMode === 1 && root.hasRecentFiles) ? recentFilesUsageModel : recentAppsUsageModel
                                delegate: Rectangle {
                                    id: recentChip
                                    readonly property var chipModel: (root.continueMode === 1 && root.hasRecentFiles) ? recentFilesUsageModel : recentAppsUsageModel
                                    visible: index < Math.max(3, Plasmoid.configuration.maxRecentApps || 6)
                                    height: 36
                                    width: visible ? Math.min(182, chipContent.implicitWidth + 22) : 0
                                    radius: 18
                                    color: rma.pressed ? root.pillActiveBg : (rma.containsMouse ? root.pillHover : root.pillSurface)
                                    border.width: 1
                                    border.color: rma.containsMouse ? Qt.rgba(root.accentColor.r, root.accentColor.g, root.accentColor.b, 0.45) : root.hairline
                                    Behavior on color { ColorAnimation { duration: 110 } }

                                    RowLayout {
                                        id: chipContent
                                        anchors.fill: parent
                                        anchors.leftMargin: 8
                                        anchors.rightMargin: 12
                                        spacing: 8

                                        Kirigami.Icon {
                                            source: model.decoration || (root.continueMode === 1 ? "text-x-generic" : "application-x-executable")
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
                                                root.openAppContextMenu(recentChip, recentChip.chipModel, index, model.favoriteId || "", acts, mouse.x, mouse.y);
                                            }
                                        }
                                        onClicked: function(mouse) {
                                            if (mouse.button === Qt.LeftButton && recentChip.chipModel && recentChip.chipModel.trigger) {
                                                recentChip.chipModel.trigger(index, "", null);
                                                root.maybeCloseAfterLaunch();
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }

                    // Smooth edge overflow fade masks
                    Rectangle {
                        anchors.right: parent.right
                        anchors.top: parent.top
                        anchors.bottom: parent.bottom
                        width: 28
                        visible: recentFlick.contentWidth > recentFlick.width + 2
                                 && recentFlick.contentX < (recentFlick.contentWidth - recentFlick.width - 2)
                        gradient: Gradient {
                            orientation: Gradient.Horizontal
                            GradientStop { position: 0.0; color: "transparent" }
                            GradientStop { position: 1.0; color: Kirigami.Theme.backgroundColor }
                        }
                    }
                    Rectangle {
                        anchors.left: parent.left
                        anchors.top: parent.top
                        anchors.bottom: parent.bottom
                        width: 22
                        visible: recentFlick.contentX > 2
                        gradient: Gradient {
                            orientation: Gradient.Horizontal
                            GradientStop { position: 0.0; color: Kirigami.Theme.backgroundColor }
                            GradientStop { position: 1.0; color: "transparent" }
                        }
                    }
                }
            }

            // =================================================================
            // 3. Material 3 Category Filter Pills (All Apps, Pinned, Recent Files, Categories)
            // =================================================================
            Item {
                Layout.fillWidth: true
                Layout.preferredHeight: 34
                visible: root.searchQuery.length === 0 && Plasmoid.configuration.showCategories !== false

                Flickable {
                    id: catFlick
                    anchors.fill: parent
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
                        spacing: 7
                        height: 34

                        component FilterPill: Rectangle {
                            id: pill
                            property string text: ""
                            property string badge: ""
                            property bool active: false
                            signal clicked()
                            height: 32
                            width: pillRow.implicitWidth + 24
                            radius: 16
                            color: pill.active ? root.pillActiveBg : (ma.containsMouse ? root.pillHover : root.pillSurface)
                            border.width: pill.active ? 1 : 0
                            border.color: Qt.rgba(root.accentColor.r, root.accentColor.g, root.accentColor.b, 0.50)
                            Behavior on color { ColorAnimation { duration: 120 } }

                            Row {
                                id: pillRow
                                anchors.centerIn: parent
                                spacing: 5

                                Text {
                                    anchors.verticalCenter: parent.verticalCenter
                                    text: pill.text
                                    font.pixelSize: 12
                                    font.weight: pill.active ? Font.DemiBold : Font.Medium
                                    color: pill.active ? root.pillActiveFg : Kirigami.Theme.textColor
                                }

                                Rectangle {
                                    visible: pill.badge.length > 0
                                    anchors.verticalCenter: parent.verticalCenter
                                    height: 17
                                    width: Math.max(17, bTxt.implicitWidth + 8)
                                    radius: 8.5
                                    color: pill.active ? root.accentColor : root.pillHover

                                    Text {
                                        id: bTxt
                                        anchors.centerIn: parent
                                        text: pill.badge
                                        font.pixelSize: 10
                                        font.weight: Font.DemiBold
                                        color: pill.active ? root.accentFg : Kirigami.Theme.disabledTextColor
                                    }
                                }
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
                            onClicked: { root.selectedTab = 0; appGrid.currentIndex = -1; appList.currentIndex = -1; }
                        }
                        FilterPill {
                            text: "Pinned"
                            badge: root.pinnedCount > 0 ? String(root.pinnedCount) : ""
                            active: root.selectedTab === 1
                            onClicked: { root.selectedTab = 1; appGrid.currentIndex = -1; appList.currentIndex = -1; }
                        }
                        FilterPill {
                            visible: root.hasRecentFiles
                            text: "Recent Files"
                            active: root.selectedTab === 2
                            onClicked: { root.selectedTab = 2; appGrid.currentIndex = -1; appList.currentIndex = -1; }
                        }
                        Repeater {
                            model: rootModel
                            delegate: FilterPill {
                                visible: (model.display || "").length > 0
                                text: model.display || ""
                                active: root.selectedTab === (index + 3)
                                onClicked: { root.selectedTab = index + 3; appGrid.currentIndex = -1; appList.currentIndex = -1; }
                            }
                        }
                    }
                }

                // Smooth edge overflow fade masks
                Rectangle {
                    anchors.right: parent.right
                    anchors.top: parent.top
                    anchors.bottom: parent.bottom
                    width: 28
                    visible: catFlick.contentWidth > catFlick.width + 2
                             && catFlick.contentX < (catFlick.contentWidth - catFlick.width - 2)
                    gradient: Gradient {
                        orientation: Gradient.Horizontal
                        GradientStop { position: 0.0; color: "transparent" }
                        GradientStop { position: 1.0; color: Kirigami.Theme.backgroundColor }
                    }
                }
                Rectangle {
                    anchors.left: parent.left
                    anchors.top: parent.top
                    anchors.bottom: parent.bottom
                    width: 22
                    visible: catFlick.contentX > 2
                    gradient: Gradient {
                        orientation: Gradient.Horizontal
                        GradientStop { position: 0.0; color: Kirigami.Theme.backgroundColor }
                        GradientStop { position: 1.0; color: "transparent" }
                    }
                }
            }

            // =================================================================
            // 4A. Browse Mode — Material 3 App Grid View
            // =================================================================
            GridView {
                id: appGrid
                Layout.fillWidth: true
                Layout.fillHeight: true
                visible: root.searchQuery.length === 0 && !launcherPopup.isListView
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
                Keys.onTabPressed: function(event) { root.cycleTab(1); currentIndex = 0; event.accepted = true; }
                Keys.onBacktabPressed: function(event) { root.cycleTab(-1); currentIndex = 0; event.accepted = true; }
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
                    if (event.key === Qt.Key_Backspace) {
                        currentIndex = -1;
                        searchInput.forceActiveFocus();
                        event.accepted = true;
                    } else if (event.text && event.text.length === 1 && event.key !== Qt.Key_Return && event.key !== Qt.Key_Enter && event.key !== Qt.Key_Escape && event.key !== Qt.Key_Space && !(event.modifiers & (Qt.ControlModifier | Qt.AltModifier | Qt.MetaModifier))) {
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
                    readonly property string itemFavId: ("favoriteId" in model && model.favoriteId) ? model.favoriteId : ""
                    readonly property bool pinned: root.isAppPinned(itemFavId)
                    readonly property bool hovered: tileMouse.containsMouse || pinMouse.containsMouse

                    Rectangle {
                        id: tileBg
                        anchors.fill: parent
                        anchors.margins: 4
                        radius: 16
                        color: tileMouse.pressed
                               ? root.pillActiveBg
                               : (isKeySelected ? root.pillActiveBg : (hovered ? root.pillHover : "transparent"))
                        border.width: isKeySelected ? 2 : (hovered ? 1 : 0)
                        border.color: isKeySelected ? root.accentColor : root.hairline
                        Behavior on color { ColorAnimation { duration: 110 } }

                        // Declared FIRST so hover quick-pin button sits cleanly above in z-order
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
                                    root.openAppContextMenu(tileBg, appGrid.model, index, itemFavId, acts, mouse.x, mouse.y);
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

                        ColumnLayout {
                            anchors.centerIn: parent
                            width: parent.width - 10
                            spacing: 6

                            // Adaptive Icon Badge (Circle / Squircle / Native)
                            Rectangle {
                                Layout.alignment: Qt.AlignHCenter
                                Layout.preferredWidth: appGrid.badgeSize
                                Layout.preferredHeight: appGrid.badgeSize
                                radius: launcherPopup.badgeRadius(appGrid.badgeSize)
                                color: root.resolvedBadgeStyle !== 2 ? root.adaptiveBadgeBg : "transparent"
                                border.width: root.resolvedBadgeStyle !== 2 ? 1 : 0
                                border.color: root.hairline
                                scale: (hovered || isKeySelected) ? 1.06 : 1.0
                                Behavior on scale { NumberAnimation { duration: 120; easing.type: Easing.OutCubic } }

                                Kirigami.Icon {
                                    anchors.centerIn: parent
                                    width: root.resolvedBadgeStyle !== 2
                                           ? Math.round(appGrid.badgeSize * 0.71)
                                           : Math.round(appGrid.badgeSize * 0.90)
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
                                font.weight: isKeySelected ? Font.DemiBold : Font.Normal
                                color: Kirigami.Theme.textColor
                            }
                        }

                        // Subtle accent pin dot when pinned (non-hovered)
                        Rectangle {
                            visible: Plasmoid.configuration.showQuickPin !== false && pinned && !hovered && root.selectedTab !== 1
                            anchors.top: parent.top
                            anchors.right: parent.right
                            anchors.topMargin: 8
                            anchors.rightMargin: 8
                            width: 6
                            height: 6
                            radius: 3
                            color: root.accentColor
                        }

                        // 1-Click Hover Quick-Pin / Unpin Circular Button
                        Rectangle {
                            visible: Plasmoid.configuration.showQuickPin !== false && hovered && itemFavId.length > 0
                            anchors.top: parent.top
                            anchors.right: parent.right
                            anchors.topMargin: 5
                            anchors.rightMargin: 5
                            width: 22
                            height: 22
                            radius: 11
                            color: pinMouse.containsMouse
                                   ? root.accentColor
                                   : (pinned ? root.pillActiveBg : root.pillSurface)
                            border.width: 1
                            border.color: pinned ? root.accentColor : root.hairline

                            Kirigami.Icon {
                                anchors.centerIn: parent
                                width: 12
                                height: 12
                                source: pinned ? "window-unpin" : "window-pin"
                                isMask: true
                                color: pinMouse.containsMouse
                                       ? root.accentFg
                                       : (pinned ? root.accentColor : Kirigami.Theme.disabledTextColor)
                            }

                            QQC2.ToolTip.visible: pinMouse.containsMouse
                            QQC2.ToolTip.text: pinned ? "Unpin from Launcher" : "Pin to Launcher"
                            QQC2.ToolTip.delay: 300

                            MouseArea {
                                id: pinMouse
                                anchors.fill: parent
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor
                                onClicked: root.toggleAppPinned(itemFavId)
                            }
                        }
                    }
                }

                // Clean empty state for Pinned / Recent Files
                ColumnLayout {
                    anchors.centerIn: parent
                    visible: appGrid.count === 0
                    spacing: 8

                    Kirigami.Icon {
                        Layout.alignment: Qt.AlignHCenter
                        source: root.selectedTab === 1 ? "window-pin" : "folder-documents-symbolic"
                        Layout.preferredWidth: 32
                        Layout.preferredHeight: 32
                        isMask: true
                        color: Kirigami.Theme.disabledTextColor
                        opacity: 0.65
                    }
                    Text {
                        Layout.alignment: Qt.AlignHCenter
                        text: root.selectedTab === 1
                              ? "No pinned apps yet — hover any app and click the pin icon"
                              : "No items in this view"
                        font.pixelSize: 12
                        color: Kirigami.Theme.disabledTextColor
                    }
                }
            }

            // =================================================================
            // 4B. Browse Mode — Detailed Material 3 List View
            // =================================================================
            ListView {
                id: appList
                Layout.fillWidth: true
                Layout.fillHeight: true
                visible: root.searchQuery.length === 0 && launcherPopup.isListView
                clip: true
                spacing: 4
                model: root.activeModel
                keyNavigationEnabled: true
                currentIndex: -1

                Keys.onUpPressed: function(event) {
                    if (currentIndex <= 0) {
                        currentIndex = -1;
                        searchInput.forceActiveFocus();
                        event.accepted = true;
                    } else {
                        decrementCurrentIndex();
                        event.accepted = true;
                    }
                }
                Keys.onTabPressed: function(event) { root.cycleTab(1); currentIndex = 0; event.accepted = true; }
                Keys.onBacktabPressed: function(event) { root.cycleTab(-1); currentIndex = 0; event.accepted = true; }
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
                    if (event.key === Qt.Key_Backspace) {
                        currentIndex = -1;
                        searchInput.forceActiveFocus();
                        event.accepted = true;
                    } else if (event.text && event.text.length === 1 && event.key !== Qt.Key_Return && event.key !== Qt.Key_Enter && event.key !== Qt.Key_Escape && event.key !== Qt.Key_Space && !(event.modifiers & (Qt.ControlModifier | Qt.AltModifier | Qt.MetaModifier))) {
                        searchInput.text = event.text;
                        searchInput.forceActiveFocus();
                        event.accepted = true;
                    }
                }

                QQC2.ScrollBar.vertical: QQC2.ScrollBar {
                    policy: QQC2.ScrollBar.AsNeeded
                }

                delegate: Rectangle {
                    id: listRowCard
                    readonly property bool isKeySelected: appList.activeFocus && ListView.isCurrentItem
                    readonly property string itemFavId: ("favoriteId" in model && model.favoriteId) ? model.favoriteId : ""
                    readonly property bool pinned: root.isAppPinned(itemFavId)
                    readonly property bool hovered: listMa.containsMouse || listPinMa.containsMouse

                    width: appList.width
                    height: 54
                    radius: 14
                    color: listMa.pressed
                           ? root.pillActiveBg
                           : (isKeySelected ? root.pillActiveBg : (hovered ? root.pillHover : "transparent"))
                    border.width: isKeySelected ? 1.5 : 0
                    border.color: root.accentColor
                    Behavior on color { ColorAnimation { duration: 110 } }

                    // Declared FIRST so hover Pin button sits cleanly above in z-order
                    MouseArea {
                        id: listMa
                        anchors.fill: parent
                        hoverEnabled: true
                        acceptedButtons: Qt.LeftButton | Qt.RightButton
                        cursorShape: Qt.PointingHandCursor
                        onPressed: function(mouse) {
                            if (mouse.button === Qt.RightButton) {
                                var acts = ("hasActionList" in model && model.hasActionList) ? model.actionList : [];
                                root.openAppContextMenu(listRowCard, appList.model, index, itemFavId, acts, mouse.x, mouse.y);
                            }
                        }
                        onClicked: function(mouse) {
                            if (mouse.button === Qt.LeftButton && appList.model && appList.model.trigger) {
                                appList.model.trigger(index, "", null);
                                root.maybeCloseAfterLaunch();
                            }
                        }
                    }

                    RowLayout {
                        anchors.fill: parent
                        anchors.leftMargin: 10
                        anchors.rightMargin: 10
                        spacing: 12

                        Rectangle {
                            Layout.preferredWidth: 38
                            Layout.preferredHeight: 38
                            radius: launcherPopup.badgeRadius(38)
                            color: root.resolvedBadgeStyle !== 2 ? root.adaptiveBadgeBg : "transparent"
                            border.width: root.resolvedBadgeStyle !== 2 ? 1 : 0
                            border.color: root.hairline

                            Kirigami.Icon {
                                anchors.centerIn: parent
                                width: root.resolvedBadgeStyle !== 2 ? 26 : 32
                                height: width
                                source: model.decoration || "application-x-executable"
                                smooth: true
                            }
                        }

                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 1

                            Text {
                                Layout.fillWidth: true
                                text: model.display || ""
                                elide: Text.ElideRight
                                font.pixelSize: 13
                                font.weight: Font.Medium
                                color: Kirigami.Theme.textColor
                            }
                            Text {
                                Layout.fillWidth: true
                                text: ("description" in model && model.description) ? model.description : ""
                                visible: text.length > 0
                                elide: Text.ElideRight
                                font.pixelSize: 11
                                color: Kirigami.Theme.disabledTextColor
                            }
                        }

                        // Inline Pin / Unpin pill
                        Rectangle {
                            visible: Plasmoid.configuration.showQuickPin !== false && itemFavId.length > 0 && (hovered || pinned)
                            Layout.preferredWidth: 28
                            Layout.preferredHeight: 28
                            radius: 14
                            color: listPinMa.containsMouse
                                   ? root.accentColor
                                   : (pinned ? root.pillActiveBg : root.pillSurface)

                            Kirigami.Icon {
                                anchors.centerIn: parent
                                width: 14
                                height: 14
                                source: pinned ? "window-unpin" : "window-pin"
                                isMask: true
                                color: listPinMa.containsMouse
                                       ? root.accentFg
                                       : (pinned ? root.accentColor : Kirigami.Theme.disabledTextColor)
                            }

                            MouseArea {
                                id: listPinMa
                                anchors.fill: parent
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor
                                onClicked: root.toggleAppPinned(itemFavId)
                            }
                        }
                    }
                }
            }

            // =================================================================
            // 4C. Search Mode — Live KRunner Results + Instant Web Search Fallback
            // =================================================================
            ColumnLayout {
                Layout.fillWidth: true
                Layout.fillHeight: true
                visible: root.searchQuery.length > 0
                spacing: 8

                ListView {
                    id: searchResults
                    Layout.fillWidth: true
                    Layout.fillHeight: true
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
                    function launchCurrent(ctrlHeld) {
                        if (ctrlHeld && Plasmoid.configuration.enableWebSearch !== false) {
                            root.openWebSearch(root.searchQuery);
                            return;
                        }
                        if (currentIndex >= 0 && model && model.trigger) {
                            model.trigger(currentIndex, "", null);
                            root.maybeCloseAfterLaunch();
                        }
                    }
                    Keys.onReturnPressed: function(event) { launchCurrent(Boolean(event.modifiers & Qt.ControlModifier)); }
                    Keys.onEnterPressed: function(event) { launchCurrent(Boolean(event.modifiers & Qt.ControlModifier)); }
                    Keys.onEscapePressed: {
                        searchInput.text = "";
                        searchInput.forceActiveFocus();
                    }

                    QQC2.ScrollBar.vertical: QQC2.ScrollBar {
                        policy: QQC2.ScrollBar.AsNeeded
                    }

                    delegate: Rectangle {
                        id: srCard
                        readonly property bool isCurrent: ListView.isCurrentItem
                        readonly property string runnerGroup: ("group" in model && model.group) ? String(model.group) : ""
                        width: searchResults.width
                        height: 54
                        radius: 14
                        color: resMa.pressed
                               ? root.pillActiveBg
                               : (isCurrent ? root.pillActiveBg : (resMa.containsMouse ? root.pillHover : "transparent"))
                        border.width: isCurrent ? 1 : 0
                        border.color: Qt.rgba(root.accentColor.r, root.accentColor.g, root.accentColor.b, 0.55)
                        Behavior on color { ColorAnimation { duration: 100 } }

                        RowLayout {
                            anchors.fill: parent
                            anchors.leftMargin: 12
                            anchors.rightMargin: 12
                            spacing: 12

                            Rectangle {
                                Layout.preferredWidth: 36
                                Layout.preferredHeight: 36
                                radius: 10
                                color: root.pillSurface

                                Kirigami.Icon {
                                    anchors.centerIn: parent
                                    width: 26
                                    height: 26
                                    source: model.decoration || "edit-find-symbolic"
                                    smooth: true
                                }
                            }

                            ColumnLayout {
                                Layout.fillWidth: true
                                spacing: 1

                                Text {
                                    Layout.fillWidth: true
                                    text: model.display || ""
                                    elide: Text.ElideRight
                                    font.pixelSize: 13
                                    font.weight: isCurrent ? Font.DemiBold : Font.Medium
                                    color: Kirigami.Theme.textColor
                                }
                                Text {
                                    Layout.fillWidth: true
                                    text: ("description" in model && model.description) ? model.description : ""
                                    visible: text.length > 0
                                    elide: Text.ElideRight
                                    font.pixelSize: 11
                                    color: Kirigami.Theme.disabledTextColor
                                }
                            }

                            // Category / Runner Pill Badge
                            Rectangle {
                                visible: srCard.runnerGroup.length > 0
                                height: 22
                                width: grpTxt.implicitWidth + 14
                                radius: 11
                                color: root.pillSurface

                                Text {
                                    id: grpTxt
                                    anchors.centerIn: parent
                                    text: srCard.runnerGroup
                                    font.pixelSize: 10
                                    font.weight: Font.Medium
                                    color: Kirigami.Theme.disabledTextColor
                                }
                            }

                            // Enter keycap badge on active match
                            Rectangle {
                                visible: isCurrent
                                height: 22
                                width: 28
                                radius: 7
                                color: root.accentColor

                                Text {
                                    anchors.centerIn: parent
                                    text: "↵"
                                    font.pixelSize: 12
                                    font.weight: Font.Bold
                                    color: root.accentFg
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
                                    root.openAppContextMenu(srCard, searchResults.model, index, model.favoriteId || "", acts, mouse.x, mouse.y);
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

                    ColumnLayout {
                        anchors.centerIn: parent
                        visible: searchResults.count === 0
                        spacing: 6

                        Kirigami.Icon {
                            Layout.alignment: Qt.AlignHCenter
                            source: "edit-find-symbolic"
                            Layout.preferredWidth: 28
                            Layout.preferredHeight: 28
                            isMask: true
                            color: Kirigami.Theme.disabledTextColor
                            opacity: 0.6
                        }
                        Text {
                            Layout.alignment: Qt.AlignHCenter
                            text: "No local matches for \"" + root.searchQuery + "\""
                            font.pixelSize: 13
                            color: Kirigami.Theme.disabledTextColor
                        }
                    }
                }

                // Instant Web Search Action Card
                Rectangle {
                    visible: Plasmoid.configuration.enableWebSearch !== false && root.searchQuery.length > 0
                    Layout.fillWidth: true
                    Layout.preferredHeight: 44
                    radius: 14
                    color: webMa.pressed ? root.pillActiveBg : (webMa.containsMouse ? root.pillHover : root.cardSurface)
                    border.width: 1
                    border.color: webMa.containsMouse ? root.accentColor : root.hairline
                    Behavior on color { ColorAnimation { duration: 110 } }

                    RowLayout {
                        anchors.fill: parent
                        anchors.leftMargin: 14
                        anchors.rightMargin: 12
                        spacing: 10

                        Kirigami.Icon {
                            source: "internet-web-browser-symbolic"
                            Layout.preferredWidth: 18
                            Layout.preferredHeight: 18
                            isMask: true
                            color: root.accentColor
                        }

                        Text {
                            Layout.fillWidth: true
                            text: "Search " + root.currentWebEngine().name + " for \"" + root.searchQuery + "\""
                            elide: Text.ElideRight
                            font.pixelSize: 12
                            font.weight: Font.Medium
                            color: Kirigami.Theme.textColor
                        }

                        Rectangle {
                            height: 22
                            width: webHintTxt.implicitWidth + 12
                            radius: 7
                            color: root.pillSurface

                            Text {
                                id: webHintTxt
                                anchors.centerIn: parent
                                text: "Ctrl+↵"
                                font.pixelSize: 10
                                font.weight: Font.DemiBold
                                color: Kirigami.Theme.disabledTextColor
                            }
                        }
                    }

                    MouseArea {
                        id: webMa
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: root.openWebSearch(root.searchQuery)
                    }
                }
            }

            // =================================================================
            // 5. Cohesive Material 3 Footer: User Profile, Quick Places & Symbolic Power Bar
            // =================================================================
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

                // User Profile Pill (click opens System Settings)
                Rectangle {
                    visible: Plasmoid.configuration.showUserProfile !== false
                    height: 36
                    width: Math.min(220, userRow.implicitWidth + 18)
                    radius: 18
                    color: userMa.pressed ? root.pillActiveBg : (userMa.containsMouse ? root.pillHover : root.pillSurface)
                    border.width: 1
                    border.color: root.hairline
                    Behavior on color { ColorAnimation { duration: 110 } }

                    RowLayout {
                        id: userRow
                        anchors.fill: parent
                        anchors.leftMargin: 6
                        anchors.rightMargin: 12
                        spacing: 8

                        Rectangle {
                            Layout.preferredWidth: 26
                            Layout.preferredHeight: 26
                            radius: 13
                            color: root.pillActiveBg
                            clip: true

                            Image {
                                id: userFaceImg
                                anchors.fill: parent
                                source: currentUser.faceIconUrl
                                fillMode: Image.PreserveAspectCrop
                                smooth: true
                                visible: status === Image.Ready
                            }

                            Text {
                                anchors.centerIn: parent
                                visible: userFaceImg.status !== Image.Ready
                                text: {
                                    var nm = currentUser.fullName || currentUser.loginName || "U";
                                    return nm.charAt(0).toUpperCase();
                                }
                                font.pixelSize: 12
                                font.weight: Font.Bold
                                color: root.pillActiveFg
                            }
                        }

                        Text {
                            Layout.fillWidth: true
                            text: currentUser.fullName || currentUser.loginName || "User"
                            elide: Text.ElideRight
                            font.pixelSize: 12
                            font.weight: Font.Medium
                            color: Kirigami.Theme.textColor
                        }
                    }

                    QQC2.ToolTip.visible: userMa.containsMouse
                    QQC2.ToolTip.text: "Open System Settings"
                    QQC2.ToolTip.delay: 350

                    MouseArea {
                        id: userMa
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: {
                            launcherExec.run("systemsettings");
                            root.maybeCloseAfterLaunch();
                        }
                    }
                }

                // Reusable Footer Symbolic Icon Button
                component FooterIconBtn: Rectangle {
                    id: footerBtn
                    property string iconName: ""
                    property string tip: ""
                    property bool danger: false
                    signal triggered()
                    width: 34
                    height: 34
                    radius: 17
                    color: fma.pressed
                           ? (footerBtn.danger ? root.dangerHover : root.pillActiveBg)
                           : (fma.containsMouse
                              ? (footerBtn.danger ? root.dangerHover : root.pillHover)
                              : root.pillSurface)
                    border.width: 1
                    border.color: fma.containsMouse && footerBtn.danger ? root.dangerFg : root.hairline
                    Behavior on color { ColorAnimation { duration: 110 } }

                    Kirigami.Icon {
                        anchors.centerIn: parent
                        width: 16
                        height: 16
                        source: footerBtn.iconName
                        isMask: true
                        color: fma.containsMouse
                               ? (footerBtn.danger ? root.dangerFg : root.accentColor)
                               : Kirigami.Theme.textColor
                    }

                    QQC2.ToolTip.visible: fma.containsMouse
                    QQC2.ToolTip.text: footerBtn.tip
                    QQC2.ToolTip.delay: 350

                    MouseArea {
                        id: fma
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: footerBtn.triggered()
                    }
                }

                // Quick Places: Home & Downloads
                FooterIconBtn {
                    visible: Plasmoid.configuration.showQuickPlaces !== false
                    iconName: "user-home-symbolic"
                    tip: "Open Home folder"
                    onTriggered: {
                        Qt.openUrlExternally(StandardPaths.writableLocation(StandardPaths.HomeLocation));
                        root.maybeCloseAfterLaunch();
                    }
                }

                FooterIconBtn {
                    visible: Plasmoid.configuration.showQuickPlaces !== false
                    iconName: "folder-download-symbolic"
                    tip: "Open Downloads folder"
                    onTriggered: {
                        Qt.openUrlExternally(StandardPaths.writableLocation(StandardPaths.DownloadLocation));
                        root.maybeCloseAfterLaunch();
                    }
                }

                // Contextual Hint / Spacer
                Text {
                    Layout.fillWidth: true
                    text: root.searchQuery.length > 0
                          ? "Enter open · Ctrl+Enter web · Esc clear"
                          : ((Plasmoid.configuration.showUserProfile === false && Plasmoid.configuration.showQuickPlaces === false)
                             ? "Tab switches categories · Arrows + Enter launch"
                             : "")
                    font.pixelSize: 11
                    color: Kirigami.Theme.disabledTextColor
                    elide: Text.ElideRight
                }

                // Symbolic Monochrome Power & Session Actions
                FooterIconBtn {
                    iconName: "system-lock-screen-symbolic"
                    tip: "Lock screen"
                    visible: Plasmoid.configuration.showPowerActions !== false && session.canLock
                    onTriggered: { root.expanded = false; session.lock(); }
                }
                FooterIconBtn {
                    iconName: "system-suspend-symbolic"
                    tip: "Sleep"
                    visible: Plasmoid.configuration.showPowerActions !== false && session.canSuspend
                    onTriggered: { root.expanded = false; session.suspend(); }
                }
                FooterIconBtn {
                    iconName: "system-log-out-symbolic"
                    tip: "Log out"
                    visible: Plasmoid.configuration.showPowerActions !== false && session.canLogout
                    onTriggered: { root.expanded = false; session.requestLogout(); }
                }
                FooterIconBtn {
                    iconName: "system-reboot-symbolic"
                    tip: "Restart"
                    visible: Plasmoid.configuration.showPowerActions !== false && session.canReboot
                    onTriggered: { root.expanded = false; session.requestReboot(); }
                }
                FooterIconBtn {
                    iconName: "system-shutdown-symbolic"
                    tip: "Shut down"
                    danger: true
                    visible: Plasmoid.configuration.showPowerActions !== false && session.canShutdown
                    onTriggered: { root.expanded = false; session.requestShutdown(); }
                }
            }
        }
    }
}
