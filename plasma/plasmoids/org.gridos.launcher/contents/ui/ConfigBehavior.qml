import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    id: cfgRoot

    property int cfg_defaultTab: 0
    property bool cfg_sortAlphabetical: true
    property bool cfg_closeOnLaunch: true
    property bool cfg_enableKRunner: true
    property bool cfg_enableWebSearch: true
    property int cfg_webSearchEngine: 0
    property string cfg_searchPlaceholder: "Search apps, files, math, or the web..."
    property int cfg_buttonStyle: 0
    property string cfg_customIconName: "start-here-gridos"

    // Shared keys & *Default declarations for zero KCM console warnings
    property var cfg_favoriteApps
    property var cfg_favoriteAppsDefault
    property var cfg_favoritesPortedToKAstats
    property var cfg_favoritesPortedToKAstatsDefault
    property var cfg_popupWidth
    property var cfg_popupWidthDefault
    property var cfg_popupHeight
    property var cfg_popupHeightDefault
    property var cfg_gridColumns
    property var cfg_gridColumnsDefault
    property var cfg_iconSize
    property var cfg_iconSizeDefault
    property var cfg_adaptiveCircles
    property var cfg_adaptiveCirclesDefault
    property var cfg_iconBadgeStyle
    property var cfg_iconBadgeStyleDefault
    property var cfg_viewMode
    property var cfg_viewModeDefault
    property var cfg_labelLines
    property var cfg_labelLinesDefault
    property var cfg_showRecentApps
    property var cfg_showRecentAppsDefault
    property var cfg_showRecentFiles
    property var cfg_showRecentFilesDefault
    property var cfg_recentOrdering
    property var cfg_recentOrderingDefault
    property var cfg_maxRecentApps
    property var cfg_maxRecentAppsDefault
    property var cfg_showCategories
    property var cfg_showCategoriesDefault
    property var cfg_showQuickPin
    property var cfg_showQuickPinDefault
    property var cfg_showFooter
    property var cfg_showFooterDefault
    property var cfg_showUserProfile
    property var cfg_showUserProfileDefault
    property var cfg_showQuickPlaces
    property var cfg_showQuickPlacesDefault
    property var cfg_showPowerActions
    property var cfg_showPowerActionsDefault
    property var cfg_defaultTabDefault
    property var cfg_sortAlphabeticalDefault
    property var cfg_closeOnLaunchDefault
    property var cfg_enableKRunnerDefault
    property var cfg_enableWebSearchDefault
    property var cfg_webSearchEngineDefault
    property var cfg_searchPlaceholderDefault
    property var cfg_buttonStyleDefault
    property var cfg_customIconNameDefault

    readonly property bool isDark: Kirigami.Theme.backgroundColor.hslLightness < 0.5
    readonly property color accent: Kirigami.Theme.highlightColor
    readonly property color accentFg: accent.hslLightness > 0.58 ? "#202124" : "#ffffff"
    readonly property color cardBg: isDark ? Qt.rgba(1, 1, 1, 0.045) : Qt.rgba(0, 0, 0, 0.032)
    readonly property color pillBg: isDark ? Qt.rgba(1, 1, 1, 0.08) : Qt.rgba(0, 0, 0, 0.055)
    readonly property color pillHover: isDark ? Qt.rgba(1, 1, 1, 0.14) : Qt.rgba(0, 0, 0, 0.095)
    readonly property color accentTint: Qt.rgba(accent.r, accent.g, accent.b, isDark ? 0.24 : 0.15)
    readonly property color accentText: isDark ? Qt.lighter(accent, 1.32) : Qt.darker(accent, 1.32)
    readonly property color hairline: isDark ? Qt.rgba(1, 1, 1, 0.10) : Qt.rgba(0, 0, 0, 0.09)

    component M3Card: Rectangle {
        property string title: ""
        property string iconName: ""
        default property alias body: cardCol.data
        Layout.fillWidth: true
        implicitHeight: outerCol.implicitHeight + 28
        radius: 18
        color: cfgRoot.cardBg
        border.width: 1
        border.color: cfgRoot.hairline

        ColumnLayout {
            id: outerCol
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.top: parent.top
            anchors.margins: 16
            spacing: 12

            RowLayout {
                Layout.fillWidth: true
                spacing: 8
                visible: title.length > 0

                Kirigami.Icon {
                    visible: iconName.length > 0
                    source: iconName
                    Layout.preferredWidth: 16
                    Layout.preferredHeight: 16
                    isMask: true
                    color: cfgRoot.accent
                }

                Text {
                    text: title
                    font.pixelSize: 13
                    font.weight: Font.DemiBold
                    color: Kirigami.Theme.textColor
                }
            }

            ColumnLayout {
                id: cardCol
                Layout.fillWidth: true
                spacing: 10
            }
        }
    }

    component M3SwitchRow: Item {
        property string title: ""
        property string subtitle: ""
        property bool checked: false
        property bool rowEnabled: true
        signal toggled(bool newValue)

        Layout.fillWidth: true
        implicitHeight: Math.max(40, rowLay.implicitHeight + 6)
        opacity: rowEnabled ? 1.0 : 0.45

        MouseArea {
            anchors.fill: parent
            enabled: rowEnabled
            cursorShape: Qt.PointingHandCursor
            onClicked: toggled(!checked)
        }

        RowLayout {
            id: rowLay
            anchors.fill: parent
            spacing: 12

            ColumnLayout {
                Layout.fillWidth: true
                spacing: 2

                Text {
                    Layout.fillWidth: true
                    text: title
                    font.pixelSize: 13
                    font.weight: Font.Medium
                    color: Kirigami.Theme.textColor
                    elide: Text.ElideRight
                }
                Text {
                    Layout.fillWidth: true
                    visible: subtitle.length > 0
                    text: subtitle
                    font.pixelSize: 11
                    color: Kirigami.Theme.disabledTextColor
                    wrapMode: Text.WordWrap
                }
            }

            Rectangle {
                Layout.preferredWidth: 44
                Layout.preferredHeight: 26
                radius: 13
                color: checked ? cfgRoot.accent : cfgRoot.pillBg
                border.width: checked ? 0 : 1.5
                border.color: cfgRoot.hairline
                Behavior on color { ColorAnimation { duration: 140 } }

                Rectangle {
                    width: checked ? 20 : 16
                    height: width
                    radius: width / 2
                    anchors.verticalCenter: parent.verticalCenter
                    x: checked ? (parent.width - width - 3) : 5
                    color: checked ? cfgRoot.accentFg : Kirigami.Theme.disabledTextColor
                    Behavior on x { NumberAnimation { duration: 140; easing.type: Easing.OutCubic } }
                    Behavior on width { NumberAnimation { duration: 140; easing.type: Easing.OutCubic } }
                }
            }
        }
    }

    component M3SegmentedRow: RowLayout {
        property string title: ""
        property var options: []
        property int currentIndex: 0
        property bool rowEnabled: true
        signal selected(int idx)

        Layout.fillWidth: true
        spacing: 12
        opacity: rowEnabled ? 1.0 : 0.45

        Text {
            Layout.fillWidth: true
            text: title
            font.pixelSize: 13
            font.weight: Font.Medium
            color: Kirigami.Theme.textColor
        }

        Rectangle {
            height: 32
            width: segRow.implicitWidth + 6
            radius: 16
            color: cfgRoot.pillBg
            border.width: 1
            border.color: cfgRoot.hairline

            Row {
                id: segRow
                anchors.centerIn: parent
                spacing: 3

                Repeater {
                    model: options
                    delegate: Rectangle {
                        readonly property bool active: index === currentIndex
                        height: 26
                        width: segTxt.implicitWidth + 18
                        radius: 13
                        color: active ? cfgRoot.accent : (segMa.containsMouse ? cfgRoot.pillHover : "transparent")
                        Behavior on color { ColorAnimation { duration: 120 } }

                        Text {
                            id: segTxt
                            anchors.centerIn: parent
                            text: modelData
                            font.pixelSize: 11
                            font.weight: active ? Font.DemiBold : Font.Medium
                            color: active ? cfgRoot.accentFg : Kirigami.Theme.textColor
                        }

                        MouseArea {
                            id: segMa
                            anchors.fill: parent
                            enabled: rowEnabled
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: selected(index)
                        }
                    }
                }
            }
        }
    }

    ColumnLayout {
        width: parent.width
        spacing: 14

        // Card 1: Startup & Launch Behavior
        M3Card {
            title: "Launch & Ordering"
            iconName: "preferences-system-windows-symbolic"

            M3SegmentedRow {
                title: "Open launcher on"
                options: ["All Apps", "Pinned", "Remember Last"]
                currentIndex: cfgRoot.cfg_defaultTab
                onSelected: function(i) { cfgRoot.cfg_defaultTab = i; }
            }

            M3SwitchRow {
                title: "Sort applications alphabetically (A–Z)"
                subtitle: "Order all category and All Apps views cleanly from A to Z"
                checked: cfgRoot.cfg_sortAlphabetical
                onToggled: function(v) { cfgRoot.cfg_sortAlphabetical = v; }
            }

            M3SwitchRow {
                title: "Close launcher after opening an app"
                subtitle: "Automatically dismiss the popup once an application or result launches"
                checked: cfgRoot.cfg_closeOnLaunch
                onToggled: function(v) { cfgRoot.cfg_closeOnLaunch = v; }
            }
        }

        // Card 2: Smart Search & Web Fallback
        M3Card {
            title: "Smart Search & Web Fallback"
            iconName: "edit-find-symbolic"

            M3SwitchRow {
                title: "Include KRunner results"
                subtitle: "Search files, calculator expressions, unit conversions, bookmarks & commands"
                checked: cfgRoot.cfg_enableKRunner
                onToggled: function(v) { cfgRoot.cfg_enableKRunner = v; }
            }

            M3SwitchRow {
                title: "Instant web search fallback"
                subtitle: "Press Ctrl+Enter or click the bottom card while searching to open in your browser"
                checked: cfgRoot.cfg_enableWebSearch
                onToggled: function(v) { cfgRoot.cfg_enableWebSearch = v; }
            }

            M3SegmentedRow {
                title: "Web search engine"
                options: ["Google", "DuckDuckGo", "Brave", "Startpage", "Kagi"]
                currentIndex: cfgRoot.cfg_webSearchEngine
                rowEnabled: cfgRoot.cfg_enableWebSearch
                onSelected: function(i) { cfgRoot.cfg_webSearchEngine = i; }
            }

            ColumnLayout {
                Layout.fillWidth: true
                spacing: 6

                Text {
                    text: "Search bar placeholder"
                    font.pixelSize: 12
                    font.weight: Font.Medium
                    color: Kirigami.Theme.disabledTextColor
                }

                QQC2.TextField {
                    Layout.fillWidth: true
                    text: cfgRoot.cfg_searchPlaceholder
                    placeholderText: "Search apps, files, math, or the web..."
                    onTextEdited: cfgRoot.cfg_searchPlaceholder = text
                }
            }
        }

        // Card 3: Visual Shelf Button Style Picker
        M3Card {
            title: "Shelf Launcher Button Style"
            iconName: "draw-brush-symbolic"

            GridLayout {
                Layout.fillWidth: true
                columns: 5
                columnSpacing: 8
                rowSpacing: 8

                Repeater {
                    model: [
                        { id: 0, label: "Everything" },
                        { id: 1, label: "9-Dot Grid" },
                        { id: 4, label: "GRID Emblem" },
                        { id: 2, label: "Search" },
                        { id: 3, label: "Custom" }
                    ]
                    delegate: Rectangle {
                        readonly property bool active: cfgRoot.cfg_buttonStyle === modelData.id
                        Layout.fillWidth: true
                        Layout.preferredHeight: 74
                        radius: 16
                        color: active ? cfgRoot.accentTint : (bMa.containsMouse ? cfgRoot.pillHover : cfgRoot.pillBg)
                        border.width: active ? 1.5 : 1
                        border.color: active ? cfgRoot.accent : cfgRoot.hairline
                        Behavior on color { ColorAnimation { duration: 120 } }

                        ColumnLayout {
                            anchors.centerIn: parent
                            spacing: 6

                            Item {
                                Layout.alignment: Qt.AlignHCenter
                                Layout.preferredWidth: 28
                                Layout.preferredHeight: 28

                                // Style 0: Everything Circle
                                Rectangle {
                                    visible: modelData.id === 0
                                    anchors.centerIn: parent
                                    width: 22
                                    height: 22
                                    radius: 11
                                    color: "transparent"
                                    border.width: 2
                                    border.color: active ? cfgRoot.accent : Kirigami.Theme.textColor
                                    Rectangle {
                                        anchors.centerIn: parent
                                        width: 9
                                        height: 9
                                        radius: 4.5
                                        color: active ? cfgRoot.accent : Kirigami.Theme.textColor
                                    }
                                }

                                // Style 1: 9-Dot Grid
                                Grid {
                                    visible: modelData.id === 1
                                    anchors.centerIn: parent
                                    columns: 3
                                    spacing: 3
                                    Repeater {
                                        model: 9
                                        Rectangle {
                                            width: 4
                                            height: 4
                                            radius: 2
                                            color: active ? cfgRoot.accent : Kirigami.Theme.textColor
                                        }
                                    }
                                }

                                // Style 4: GRID OS 2x2 Emblem
                                Grid {
                                    visible: modelData.id === 4
                                    anchors.centerIn: parent
                                    columns: 2
                                    spacing: 3
                                    Rectangle { width: 9; height: 9; radius: 3; color: cfgRoot.accent }
                                    Rectangle { width: 9; height: 9; radius: 3; color: active ? cfgRoot.accentText : Kirigami.Theme.disabledTextColor; opacity: 0.7 }
                                    Rectangle { width: 9; height: 9; radius: 3; color: active ? cfgRoot.accentText : Kirigami.Theme.disabledTextColor; opacity: 0.7 }
                                    Rectangle { width: 9; height: 9; radius: 3; color: cfgRoot.accent; opacity: 0.9 }
                                }

                                // Style 2: Search Magnifier
                                Kirigami.Icon {
                                    visible: modelData.id === 2
                                    anchors.centerIn: parent
                                    width: 20
                                    height: 20
                                    source: "edit-find-symbolic"
                                    isMask: true
                                    color: active ? cfgRoot.accent : Kirigami.Theme.textColor
                                }

                                // Style 3: Custom Icon
                                Kirigami.Icon {
                                    visible: modelData.id === 3
                                    anchors.centerIn: parent
                                    width: 22
                                    height: 22
                                    source: cfgRoot.cfg_customIconName || "start-here-gridos"
                                }
                            }

                            Text {
                                Layout.alignment: Qt.AlignHCenter
                                text: modelData.label
                                font.pixelSize: 10
                                font.weight: active ? Font.DemiBold : Font.Medium
                                color: active ? cfgRoot.accentText : Kirigami.Theme.textColor
                            }
                        }

                        MouseArea {
                            id: bMa
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: cfgRoot.cfg_buttonStyle = modelData.id
                        }
                    }
                }
            }

            ColumnLayout {
                Layout.fillWidth: true
                spacing: 6
                visible: cfgRoot.cfg_buttonStyle === 3

                Text {
                    text: "Custom icon name"
                    font.pixelSize: 12
                    font.weight: Font.Medium
                    color: Kirigami.Theme.disabledTextColor
                }

                QQC2.TextField {
                    Layout.fillWidth: true
                    text: cfgRoot.cfg_customIconName
                    placeholderText: "e.g. start-here-gridos, start-here-kde"
                    onTextEdited: cfgRoot.cfg_customIconName = text
                }
            }
        }
    }
}
