import QtQuick

Rectangle {
    id: root
    color: "#ffffff"
    property int stage: 0
    property bool introPlayed: false

    onStageChanged: {
        if (stage >= 5) {
            progressFade.start();
        }
    }

    Column {
        id: content
        anchors.centerIn: parent
        spacing: 24
        opacity: 1.0
        scale: 1.0

        Image {
            id: logo
            anchors.horizontalCenter: parent.horizontalCenter
            width: 128
            height: 128
            source: "images/gridos-logo.svg"
            sourceSize.width: 128
            sourceSize.height: 128
            fillMode: Image.PreserveAspectFit
            smooth: true
            mipmap: true
        }

        Row {
            anchors.horizontalCenter: parent.horizontalCenter
            spacing: 8
            Text {
                text: "GRID"
                font.family: "Roboto"
                font.pixelSize: 36
                font.weight: Font.Bold
                font.letterSpacing: 3
                color: "#202124"
            }
            Text {
                text: "OS"
                font.family: "Roboto"
                font.pixelSize: 36
                font.weight: Font.Light
                font.letterSpacing: 2
                color: "#1a73e8"
            }
        }
            Text {
                text: "OS"
                font.family: "Roboto"
                font.pixelSize: 38
                font.weight: Font.Medium
                color: "#202124"
            }
        }

        Item {
            width: 240
            height: 16
            anchors.horizontalCenter: parent.horizontalCenter

            // Authentic GRID OS Material indeterminate progress pill
            Rectangle {
                id: progressTrack
                anchors.centerIn: parent
                width: 240
                height: 4
                radius: 2
                color: "#d3e3fd"
                clip: true

                Rectangle {
                    id: progressBar
                    width: 92
                    height: parent.height
                    radius: 2
                    color: "#1a73e8"

                    SequentialAnimation on x {
                        loops: Animation.Infinite
                        running: true
                        NumberAnimation {
                            from: -92
                            to: 240
                            duration: 1100
                            easing.type: Easing.InOutCubic
                        }
                    }
                }
            }
        }

        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: "Powered by KDE Plasma 6"
            font.family: "Roboto"
            font.pixelSize: 13
            color: "#80868b"
        }
    }

    // Gentle one-shot entrance without ever resetting back to 0 on rapid stage changes
    ParallelAnimation {
        id: introAnim
        NumberAnimation {
            target: content
            property: "opacity"
            from: 0.55
            to: 1.0
            duration: 220
            easing.type: Easing.OutCubic
        }
        NumberAnimation {
            target: content
            property: "scale"
            from: 0.96
            to: 1.0
            duration: 220
            easing.type: Easing.OutCubic
        }
    }

    OpacityAnimator {
        id: progressFade
        target: progressTrack
        from: 1.0
        to: 0.0
        duration: 240
    }

    Component.onCompleted: {
        if (!introPlayed) {
            introPlayed = true;
            introAnim.start();
        }
    }
}
