import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    id: cfgRoot

    // Writable KCM properties watched by Plasma 6 AppletConfiguration
    property int cfg_popupWidth: 680
    property int cfg_popupHeight: 620
    property int cfg_gridColumns: 5
    property int cfg_iconSize: 48
    property bool cfg_adaptiveCircles: true
    property int cfg_iconBadgeStyle: 0
    property int cfg_viewMode: 0
    property int cfg_labelLines: 1
    property bool cfg_showRecentApps: true
    property bool cfg_showRecentFiles: true
    property int cfg_recentOrdering: 0
    property int cfg_maxRecentApps: 6
    property bool cfg_showCategories: true
    property bool cfg_showQuickPin: true
    property bool cfg_showFooter: true
    property bool cfg_showUserProfile: true
    property bool cfg_showQuickPlaces: true
    property bool cfg_showPowerActions: true

    // Shared keys & *Default declarations to guarantee zero KCM console warnings
    property var cfg_favoriteApps
    property var cfg_favoriteAppsDefault
    property var cfg_favoritesPortedToKAstats
    property var cfg_favoritesPortedToKAstatsDefault
    property var cfg_popupWidthDefault
    property var cfg_popupHeightDefault
    property var cfg_gridColumnsDefault
    property var cfg_iconSizeDefault
    property var cfg_adaptiveCirclesDefault
    property var cfg_iconBadgeStyleDefault
    property var cfg_viewModeDefault
    property var cfg_labelLinesDefault
    property var cfg_showRecentAppsDefault
    property var cfg_showRecentFilesDefault
    property var cfg_recentOrderingDefault
    property var cfg_maxRecentAppsDefault
    property var cfg_showCategoriesDefault
    property var cfg_showQuickPinDefault
    property var cfg_showFooterDefault
    property var cfg_showUserProfileDefault
    property var cfg_showQuickPlacesDefault
    property var cfg_showPowerActionsDefault
    property var cfg_defaultTab
    property var cfg_defaultTabDefault
    property var cfg_sortAlphabetical
    property var cfg_sortAlphabeticalDefault
    property var cfg_closeOnLaunch
    property var cfg_closeOnLaunchDefault
    property var cfg_enableKRunner
    property var cfg_enableKRunnerDefault
    property var cfg_enableWebSearch
    property var cfg_enableWebSearchDefault
    property var cfg_webSearchEngine
    property var cfg_webSearchEngineDefault
    property var cfg_searchPlaceholder
    property var cfg_searchPlaceholderDefault
    property var cfg_buttonStyle
    property var cfg_buttonStyleDefault
    property var cfg_customIconName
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

    // Reusable Material 3 Section Card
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

    // Reusable Material 3 Animated Toggle Row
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

    // Reusable Material 3 Slider Row with Value Pill
    component M3SliderRow: ColumnLayout {
        property string title: ""
        property string unit: ""
        property int val: 0
        property int minVal: 0
        property int maxVal: 100
        property int step: 1
        property bool rowEnabled: true
        signal edited(int newVal)

        Layout.fillWidth: true
        spacing: 4
        opacity: rowEnabled ? 1.0 : 0.45

        RowLayout {
            Layout.fillWidth: true

            Text {
                Layout.fillWidth: true
                text: title
                font.pixelSize: 13
                font.weight: Font.Medium
                color: Kirigami.Theme.textColor
            }

            Rectangle {
                height: 24
                width: valLbl.implicitWidth + 16
                radius: 12
                color: cfgRoot.accentTint

                Text {
                    id: valLbl
                    anchors.centerIn: parent
                    text: val + (unit.length > 0 ? (" " + unit) : "")
                    font.pixelSize: 11
                    font.weight: Font.DemiBold
                    color: cfgRoot.accentText
                }
            }
        }

        QQC2.Slider {
            Layout.fillWidth: true
            enabled: rowEnabled
            from: minVal
            to: maxVal
            stepSize: step
            snapMode: QQC2.Slider.SnapAlways
            value: val
            onMoved: edited(Math.round(value))
        }
    }

    // Reusable Material 3 Segmented Selector Row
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
                        width: segTxt.implicitWidth + 20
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

        // Card 1: Window Size & Quick Presets
        M3Card {
            title: "Popup Window & Size Presets"
            iconName: "view-fullscreen-symbolic"

            RowLayout {
                Layout.fillWidth: true
                spacing: 8

                Repeater {
                    model: [
                        { label: "Compact",   sub: "580×520", w: 580, h: 520, cols: 4 },
                        { label: "Balanced",  sub: "680×620", w: 680, h: 620, cols: 5 },
                        { label: "Spacious",  sub: "780×680", w: 780, h: 680, cols: 6 },
                        { label: "Ultrawide", sub: "880×700", w: 880, h: 700, cols: 7 }
                    ]
                    delegate: Rectangle {
                        readonly property bool isMatch: cfgRoot.cfg_popupWidth === modelData.w
                                                        && cfgRoot.cfg_popupHeight === modelData.h
                        Layout.fillWidth: true
                        Layout.preferredHeight: 48
                        radius: 14
                        color: isMatch ? cfgRoot.accentTint : (pMa.containsMouse ? cfgRoot.pillHover : cfgRoot.pillBg)
                        border.width: isMatch ? 1.5 : 1
                        border.color: isMatch ? cfgRoot.accent : cfgRoot.hairline
                        Behavior on color { ColorAnimation { duration: 120 } }

                        ColumnLayout {
                            anchors.centerIn: parent
                            spacing: 1
                            Text {
                                Layout.alignment: Qt.AlignHCenter
                                text: modelData.label
                                font.pixelSize: 12
                                font.weight: isMatch ? Font.DemiBold : Font.Medium
                                color: isMatch ? cfgRoot.accentText : Kirigami.Theme.textColor
                            }
                            Text {
                                Layout.alignment: Qt.AlignHCenter
                                text: modelData.sub
                                font.pixelSize: 10
                                color: Kirigami.Theme.disabledTextColor
                            }
                        }

                        MouseArea {
                            id: pMa
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                cfgRoot.cfg_popupWidth = modelData.w;
                                cfgRoot.cfg_popupHeight = modelData.h;
                                cfgRoot.cfg_gridColumns = modelData.cols;
                            }
                        }
                    }
                }
            }

            M3SliderRow {
                title: "Popup width"
                unit: "px"
                val: cfgRoot.cfg_popupWidth
                minVal: 520
                maxVal: 960
                step: 20
                onEdited: function(v) { cfgRoot.cfg_popupWidth = v; }
            }

            M3SliderRow {
                title: "Popup height"
                unit: "px"
                val: cfgRoot.cfg_popupHeight
                minVal: 460
                maxVal: 860
                step: 20
                onEdited: function(v) { cfgRoot.cfg_popupHeight = v; }
            }
        }

        // Card 2: App Grid, List View & Icon Badges
        M3Card {
            title: "App View & Icon Style"
            iconName: "view-grid-symbolic"

            M3SegmentedRow {
                title: "Default app view"
                options: ["App Grid", "Detailed List"]
                currentIndex: cfgRoot.cfg_viewMode
                onSelected: function(i) { cfgRoot.cfg_viewMode = i; }
            }

            M3SliderRow {
                title: "App grid columns"
                unit: "cols"
                val: cfgRoot.cfg_gridColumns
                minVal: 4
                maxVal: 8
                step: 1
                rowEnabled: cfgRoot.cfg_viewMode === 0
                onEdited: function(v) { cfgRoot.cfg_gridColumns = v; }
            }

            M3SliderRow {
                title: "App icon size"
                unit: "px"
                val: cfgRoot.cfg_iconSize
                minVal: 36
                maxVal: 64
                step: 4
                onEdited: function(v) { cfgRoot.cfg_iconSize = v; }
            }

            M3SegmentedRow {
                title: "Adaptive icon badge"
                options: ["Circle", "Squircle", "None"]
                currentIndex: cfgRoot.cfg_iconBadgeStyle
                onSelected: function(i) {
                    cfgRoot.cfg_iconBadgeStyle = i;
                    cfgRoot.cfg_adaptiveCircles = (i !== 2);
                }
            }

            M3SegmentedRow {
                title: "App label lines"
                options: ["1 line", "2 lines"]
                currentIndex: Math.max(0, Math.min(1, cfgRoot.cfg_labelLines - 1))
                rowEnabled: cfgRoot.cfg_viewMode === 0
                onSelected: function(i) { cfgRoot.cfg_labelLines = i + 1; }
            }

            M3SwitchRow {
                title: "Quick-pin indicator & hover button"
                subtitle: "Show accent pin badge on pinned apps and one-click pin/unpin on hover"
                checked: cfgRoot.cfg_showQuickPin
                onToggled: function(v) { cfgRoot.cfg_showQuickPin = v; }
            }
        }

        // Card 3: Visible Sections & Footer
        M3Card {
            title: "Sections & Footer Bar"
            iconName: "view-list-details-symbolic"

            M3SwitchRow {
                title: "Continue strip (Recent Apps)"
                subtitle: "Show quick-resume app chips at the top of the launcher"
                checked: cfgRoot.cfg_showRecentApps
                onToggled: function(v) { cfgRoot.cfg_showRecentApps = v; }
            }

            M3SegmentedRow {
                title: "Continue strip ordering"
                options: ["Recently Used", "Most Used"]
                currentIndex: cfgRoot.cfg_recentOrdering
                rowEnabled: cfgRoot.cfg_showRecentApps
                onSelected: function(i) { cfgRoot.cfg_recentOrdering = i; }
            }

            M3SliderRow {
                title: "Max recent chips"
                unit: "items"
                val: cfgRoot.cfg_maxRecentApps
                minVal: 3
                maxVal: 8
                step: 1
                rowEnabled: cfgRoot.cfg_showRecentApps
                onEdited: function(v) { cfgRoot.cfg_maxRecentApps = v; }
            }

            M3SwitchRow {
                title: "Recent Files integration"
                subtitle: "Include Recent Files toggle in the Continue strip and a Recent Files filter pill"
                checked: cfgRoot.cfg_showRecentFiles
                onToggled: function(v) { cfgRoot.cfg_showRecentFiles = v; }
            }

            M3SwitchRow {
                title: "Category filter pills"
                subtitle: "Show All Apps, Pinned, Recent Files & category pills"
                checked: cfgRoot.cfg_showCategories
                onToggled: function(v) { cfgRoot.cfg_showCategories = v; }
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 1
                color: cfgRoot.hairline
            }

            M3SwitchRow {
                title: "Footer bar"
                subtitle: "Show bottom bar with user profile, quick places, and power buttons"
                checked: cfgRoot.cfg_showFooter
                onToggled: function(v) { cfgRoot.cfg_showFooter = v; }
            }

            M3SwitchRow {
                title: "User profile badge"
                subtitle: "Show avatar and account name (click to open System Settings)"
                checked: cfgRoot.cfg_showUserProfile
                rowEnabled: cfgRoot.cfg_showFooter
                onToggled: function(v) { cfgRoot.cfg_showUserProfile = v; }
            }

            M3SwitchRow {
                title: "Quick places (Home & Downloads)"
                subtitle: "One-click folder shortcuts in the launcher footer"
                checked: cfgRoot.cfg_showQuickPlaces
                rowEnabled: cfgRoot.cfg_showFooter
                onToggled: function(v) { cfgRoot.cfg_showQuickPlaces = v; }
            }

            M3SwitchRow {
                title: "Power & session buttons"
                subtitle: "Show Lock, Sleep, Log Out, Restart, and Shut Down buttons"
                checked: cfgRoot.cfg_showPowerActions
                rowEnabled: cfgRoot.cfg_showFooter
                onToggled: function(v) { cfgRoot.cfg_showPowerActions = v; }
            }
        }
    }
}
