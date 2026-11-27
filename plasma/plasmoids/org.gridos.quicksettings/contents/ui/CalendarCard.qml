import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

// Pure QtQuick GRID OS Material You Month Calendar Card (Monday-first, circular today badge)
ColumnLayout {
    id: calRoot
    property bool isDark: true
    property color accentColor: Kirigami.Theme.highlightColor
    property color accentTextColor: "#202124"
    property color surfaceTile: Qt.rgba(1, 1, 1, 0.08)
    property color surfaceHover: Qt.rgba(1, 1, 1, 0.14)
    property color hairline: Qt.rgba(1, 1, 1, 0.12)

    property date today: new Date()
    property int displayYear: today.getFullYear()
    property int displayMonth: today.getMonth() // 0..11

    spacing: 10

    readonly property var monthTitle: Qt.formatDate(new Date(displayYear, displayMonth, 1), "MMMM yyyy")

    function shiftMonth(delta) {
        var d = new Date(displayYear, displayMonth + delta, 1);
        displayYear = d.getFullYear();
        displayMonth = d.getMonth();
    }

    function jumpToday() {
        today = new Date();
        displayYear = today.getFullYear();
        displayMonth = today.getMonth();
    }

    // Build 42-cell calendar grid (Monday = column 0)
    readonly property var calendarCells: {
        var first = new Date(displayYear, displayMonth, 1);
        var jsDay = first.getDay(); // 0=Sun..6=Sat
        var mondayOffset = (jsDay + 6) % 7;
        var daysInMonth = new Date(displayYear, displayMonth + 1, 0).getDate();
        var prevDays = new Date(displayYear, displayMonth, 0).getDate();
        var tY = today.getFullYear();
        var tM = today.getMonth();
        var tD = today.getDate();

        var cells = [];
        for (var i = 0; i < 42; ++i) {
            var dayNum = i - mondayOffset + 1;
            var inMonth = true;
            if (dayNum <= 0) {
                dayNum = prevDays + dayNum;
                inMonth = false;
            } else if (dayNum > daysInMonth) {
                dayNum = dayNum - daysInMonth;
                inMonth = false;
            }
            var isToday = inMonth && (displayYear === tY) && (displayMonth === tM) && (dayNum === tD);
            cells.push({ day: dayNum, inMonth: inMonth, isToday: isToday });
        }
        return cells;
    }

    // Month Navigation Header
    RowLayout {
        Layout.fillWidth: true
        spacing: 6

        Text {
            text: calRoot.monthTitle
            font.pixelSize: 15
            font.weight: Font.DemiBold
            color: Kirigami.Theme.textColor
            font.capitalization: Font.Capitalize
            Layout.fillWidth: true
        }

        Rectangle {
            width: 58
            height: 28
            radius: 14
            color: todayMa.containsMouse ? calRoot.surfaceHover : calRoot.surfaceTile
            Text {
                anchors.centerIn: parent
                text: "Today"
                font.pixelSize: 11
                font.weight: Font.DemiBold
                color: calRoot.accentColor
            }
            MouseArea {
                id: todayMa
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: calRoot.jumpToday()
            }
        }

        Rectangle {
            width: 28
            height: 28
            radius: 14
            color: prevMa.containsMouse ? calRoot.surfaceHover : calRoot.surfaceTile
            Kirigami.Icon {
                anchors.centerIn: parent
                width: 14
                height: 14
                source: "go-previous"
                isMask: true
                color: Kirigami.Theme.textColor
            }
            MouseArea {
                id: prevMa
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: calRoot.shiftMonth(-1)
            }
        }

        Rectangle {
            width: 28
            height: 28
            radius: 14
            color: nextMa.containsMouse ? calRoot.surfaceHover : calRoot.surfaceTile
            Kirigami.Icon {
                anchors.centerIn: parent
                width: 14
                height: 14
                source: "go-next"
                isMask: true
                color: Kirigami.Theme.textColor
            }
            MouseArea {
                id: nextMa
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: calRoot.shiftMonth(1)
            }
        }
    }

    // Weekday Header Row (Monday -> Sunday)
    GridLayout {
        Layout.fillWidth: true
        columns: 7
        columnSpacing: 2
        rowSpacing: 4

        Repeater {
            model: ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]
            delegate: Text {
                Layout.fillWidth: true
                horizontalAlignment: Text.AlignHCenter
                text: modelData
                font.pixelSize: 11
                font.weight: Font.DemiBold
                color: Kirigami.Theme.disabledTextColor
            }
        }

        Repeater {
            model: calRoot.calendarCells
            delegate: Item {
                Layout.fillWidth: true
                Layout.preferredHeight: 34

                Rectangle {
                    anchors.centerIn: parent
                    width: 30
                    height: 30
                    radius: 15
                    color: modelData.isToday ? calRoot.accentColor : "transparent"

                    Text {
                        anchors.centerIn: parent
                        text: modelData.day
                        font.pixelSize: 12
                        font.weight: modelData.isToday ? Font.Bold : Font.Medium
                        color: modelData.isToday
                               ? calRoot.accentTextColor
                               : (modelData.inMonth ? Kirigami.Theme.textColor : Kirigami.Theme.disabledTextColor)
                        opacity: modelData.inMonth ? 1.0 : 0.45
                    }
                }
            }
        }
    }
}
