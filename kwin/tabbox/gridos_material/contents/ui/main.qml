/*
 * GRID OS Material You KWin 6 Window Switcher (Alt+Tab TabBox)
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

import QtQuick
import QtQuick.Layouts
import org.kde.plasma.core as PlasmaCore
import org.kde.kwin as KWin
import org.kde.kirigami as Kirigami

KWin.TabBoxSwitcher {
    id: tabBox

    Instantiator {
        active: tabBox.visible
        delegate: PlasmaCore.Dialog {
            location: PlasmaCore.Types.Floating
            visible: true
            flags: Qt.Popup | Qt.X11BypassWindowManagerHint
            x: tabBox.screenGeometry.x + tabBox.screenGeometry.width * 0.5 - dialogMainItem.width * 0.5
            y: tabBox.screenGeometry.y + tabBox.screenGeometry.height * 0.5 - dialogMainItem.height * 0.5

            mainItem: FocusScope {
                id: dialogMainItem
                focus: true

                readonly property bool isDark: Kirigami.Theme.backgroundColor.hslLightness < 0.5
                readonly property color accentColor: Kirigami.Theme.highlightColor
                readonly property color cardBg: isDark ? Qt.rgba(1, 1, 1, 0.065) : Qt.rgba(0, 0, 0, 0.04)
                readonly property color cardHover: isDark ? Qt.rgba(1, 1, 1, 0.11) : Qt.rgba(0, 0, 0, 0.075)
                readonly property color cardSelectedBg: Qt.rgba(accentColor.r, accentColor.g, accentColor.b, isDark ? 0.22 : 0.14)
                readonly property color hairline: isDark ? Qt.rgba(1, 1, 1, 0.12) : Qt.rgba(0, 0, 0, 0.10)

                readonly property int maxWidth: Math.round(tabBox.screenGeometry.width * 0.86)
                readonly property int maxHeight: Math.round(tabBox.screenGeometry.height * 0.72)
                readonly property real screenFactor: Math.max(1.2, Math.min(2.4, tabBox.screenGeometry.width / Math.max(1, tabBox.screenGeometry.height)))

                readonly property int outerPad: 14
                readonly property int cardWidth: 268
                readonly property int thumbHeight: Math.round(236 / screenFactor)
                readonly property int cardHeight: thumbHeight + 62
                readonly property int cellPad: 12

                readonly property int cellW: cardWidth + cellPad
                readonly property int cellH: cardHeight + cellPad
                readonly property int maxCols: Math.max(1, Math.floor((maxWidth - outerPad * 2) / cellW))
                readonly property int gridCols: Math.max(1, Math.min(thumbnailGridView.count, Math.min(maxCols, 5)))
                readonly property int gridRows: Math.max(1, Math.ceil(thumbnailGridView.count / gridCols))

                width: Math.min(maxWidth, outerPad * 2 + gridCols * cellW)
                height: Math.min(maxHeight, outerPad * 2 + gridRows * cellH + 34)
                clip: true

                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: dialogMainItem.outerPad
                    spacing: 10

                    // Top subtle Material You switcher header
                    RowLayout {
                        Layout.fillWidth: true
                        Layout.leftMargin: 6
                        Layout.rightMargin: 6
                        spacing: 8

                        Rectangle {
                            width: 8
                            height: 8
                            radius: 4
                            color: dialogMainItem.accentColor
                        }
                        Text {
                            text: "Open Windows"
                            font.pixelSize: 12
                            font.weight: Font.DemiBold
                            color: Kirigami.Theme.textColor
                            Layout.fillWidth: true
                        }
                        Text {
                            text: thumbnailGridView.count === 1 ? "1 window" : (thumbnailGridView.count + " windows")
                            font.pixelSize: 11
                            color: Kirigami.Theme.disabledTextColor
                        }
                    }

                    GridView {
                        id: thumbnailGridView
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        focus: true
                        clip: true
                        model: tabBox.model
                        currentIndex: tabBox.currentIndex
                        cellWidth: dialogMainItem.cellW
                        cellHeight: dialogMainItem.cellH
                        keyNavigationWraps: true
                        highlightMoveDuration: 120

                        delegate: Item {
                            id: cardWrapper
                            width: thumbnailGridView.cellWidth
                            height: thumbnailGridView.cellHeight

                            readonly property bool isCurrent: GridView.isCurrentItem

                            Rectangle {
                                id: card
                                anchors.fill: parent
                                anchors.margins: dialogMainItem.cellPad / 2
                                radius: 18
                                color: cardWrapper.isCurrent
                                       ? dialogMainItem.cardSelectedBg
                                       : (cardMa.containsMouse ? dialogMainItem.cardHover : dialogMainItem.cardBg)
                                border.width: cardWrapper.isCurrent ? 2 : 1
                                border.color: cardWrapper.isCurrent ? dialogMainItem.accentColor : dialogMainItem.hairline
                                Behavior on color { ColorAnimation { duration: 110 } }
                                Behavior on border.color { ColorAnimation { duration: 110 } }

                                ColumnLayout {
                                    anchors.fill: parent
                                    anchors.margins: 10
                                    spacing: 8

                                    // Card header: App icon pill + window title + hover close button
                                    RowLayout {
                                        Layout.fillWidth: true
                                        spacing: 8

                                        Kirigami.Icon {
                                            source: model.icon
                                            Layout.preferredWidth: 20
                                            Layout.preferredHeight: 20
                                        }

                                        Text {
                                            Layout.fillWidth: true
                                            text: model.caption || ""
                                            textFormat: Text.PlainText
                                            elide: Text.ElideRight
                                            font.pixelSize: 12
                                            font.weight: cardWrapper.isCurrent ? Font.DemiBold : Font.Medium
                                            color: Kirigami.Theme.textColor
                                        }

                                        Rectangle {
                                            id: closePill
                                            visible: model.closeable && typeof tabBox.model.close !== "undefined"
                                                     && (cardMa.containsMouse || closeMa.containsMouse || cardWrapper.isCurrent)
                                            Layout.preferredWidth: 22
                                            Layout.preferredHeight: 22
                                            radius: 11
                                            z: 3
                                            color: closeMa.containsMouse
                                                   ? (dialogMainItem.isDark ? Qt.rgba(0.95, 0.54, 0.51, 0.30) : Qt.rgba(0.85, 0.19, 0.15, 0.18))
                                                   : (dialogMainItem.isDark ? Qt.rgba(1, 1, 1, 0.10) : Qt.rgba(0, 0, 0, 0.08))

                                            Kirigami.Icon {
                                                anchors.centerIn: parent
                                                width: 12
                                                height: 12
                                                source: "window-close-symbolic"
                                                isMask: true
                                                color: Kirigami.Theme.textColor
                                            }

                                            MouseArea {
                                                id: closeMa
                                                anchors.fill: parent
                                                hoverEnabled: true
                                                cursorShape: Qt.PointingHandCursor
                                                onClicked: tabBox.model.close(index)
                                            }
                                        }
                                    }

                                    // Rounded Live Window Thumbnail container
                                    Rectangle {
                                        Layout.fillWidth: true
                                        Layout.fillHeight: true
                                        radius: 12
                                        color: dialogMainItem.isDark ? Qt.rgba(0, 0, 0, 0.32) : Qt.rgba(0, 0, 0, 0.06)
                                        clip: true

                                        KWin.WindowThumbnail {
                                            anchors.fill: parent
                                            anchors.margins: 2
                                            wId: windowId
                                        }
                                    }
                                }

                                MouseArea {
                                    id: cardMa
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: tabBox.model.activate(index)
                                }
                            }
                        }

                        onCurrentIndexChanged: tabBox.currentIndex = thumbnailGridView.currentIndex
                    }
                }

                Kirigami.PlaceholderMessage {
                    anchors.centerIn: parent
                    width: parent.width - Kirigami.Units.largeSpacing * 2
                    icon.source: "edit-none"
                    text: "No open windows"
                    visible: thumbnailGridView.count === 0
                }

                Keys.onPressed: function(event) {
                    if (event.key === Qt.Key_Left) {
                        thumbnailGridView.moveCurrentIndexLeft();
                    } else if (event.key === Qt.Key_Right) {
                        thumbnailGridView.moveCurrentIndexRight();
                    } else if (event.key === Qt.Key_Up) {
                        thumbnailGridView.moveCurrentIndexUp();
                    } else if (event.key === Qt.Key_Down) {
                        thumbnailGridView.moveCurrentIndexDown();
                    } else {
                        return;
                    }
                    thumbnailGridView.currentIndexChanged(thumbnailGridView.currentIndex);
                }
            }

            onSceneGraphError: () => {}
        }
    }
}
