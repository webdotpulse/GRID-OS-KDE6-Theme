import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2

import org.kde.kirigami as Kirigami
import org.kde.kscreenlocker as ScreenLocker
import org.kde.plasma.private.keyboardindicator as KeyboardIndicator
import org.kde.plasma.private.sessions

Item {
    id: lockScreenUi
    Kirigami.Theme.inherit: false
    Kirigami.Theme.colorSet: Kirigami.Theme.Complementary

    readonly property color accentColor: Kirigami.Theme.highlightColor
    readonly property color fgPrimary: "#e8eaed"
    readonly property color fgSecondary: "#bdc1c6"
    readonly property color pillBg: Qt.rgba(32/255, 33/255, 36/255, 0.72)
    readonly property color pillHover: Qt.rgba(52/255, 55/255, 62/255, 0.85)
    readonly property color pillBorder: Qt.rgba(1, 1, 1, 0.16)

    property date now: new Date()
    property bool unlockBusy: false

    Timer {
        interval: 1000
        running: true
        repeat: true
        triggeredOnStart: true
        onTriggered: lockScreenUi.now = new Date()
    }

    SessionManagement { id: sessionManagement }

    KeyboardIndicator.KeyState {
        id: capsLockState
        key: Qt.Key_CapsLock
    }

    function handleMessage(msg) {
        if (!msg) return;
        if (!root.notification) {
            root.notification = msg;
        } else if (root.notification.indexOf(msg) !== -1) {
            root.notificationRepeated();
        } else {
            root.notification += " · " + msg;
        }
    }

    function submitPassword() {
        if (authenticator.graceLocked) return;
        unlockBusy = true;
        authenticator.respond(passwordField.text);
    }

    Connections {
        target: authenticator
        function onFailed(kind) {
            if (kind !== 0) return;
            unlockBusy = false;
            lockScreenUi.handleMessage("Incorrect password");
            shakeAnim.start();
            graceTimer.restart();
            msgClearTimer.restart();
        }
        function onSucceeded() {
            unlockBusy = false;
            Qt.quit();
        }
        function onInfoMessageChanged() { lockScreenUi.handleMessage(authenticator.infoMessage); }
        function onErrorMessageChanged() { lockScreenUi.handleMessage(authenticator.errorMessage); }
        function onPromptForSecretChanged() {
            unlockBusy = false;
            passwordField.forceActiveFocus();
        }
    }

    Connections {
        target: root
        function onClearPassword() {
            passwordField.text = "";
            passwordField.forceActiveFocus();
        }
    }

    Timer {
        id: graceTimer
        interval: 2500
        onTriggered: {
            root.clearPassword();
            authenticator.startAuthenticating();
        }
    }

    Timer {
        id: msgClearTimer
        interval: 4000
        onTriggered: root.notification = ""
    }

    Component.onCompleted: {
        authenticator.startAuthenticating();
        passwordField.forceActiveFocus();
    }

    // Frosted dark gradient scrim over wallpaper
    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            GradientStop { position: 0.0; color: Qt.rgba(16/255, 18/255, 22/255, 0.38) }
            GradientStop { position: 0.5; color: Qt.rgba(16/255, 18/255, 22/255, 0.56) }
            GradientStop { position: 1.0; color: Qt.rgba(16/255, 18/255, 22/255, 0.72) }
        }
    }

    // Center GRID OS Sign-In Column
    ColumnLayout {
        id: centerCol
        anchors.centerIn: parent
        spacing: 16

        SequentialAnimation {
            id: shakeAnim
            NumberAnimation { target: passwordPill; property: "x"; to: -10; duration: 55 }
            NumberAnimation { target: passwordPill; property: "x"; to: 10; duration: 55 }
            NumberAnimation { target: passwordPill; property: "x"; to: -6; duration: 50 }
            NumberAnimation { target: passwordPill; property: "x"; to: 6; duration: 50 }
            NumberAnimation { target: passwordPill; property: "x"; to: 0; duration: 45 }
        }

        // Large GRID OS Clock
        Text {
            Layout.alignment: Qt.AlignHCenter
            text: Qt.formatTime(lockScreenUi.now, "HH:mm")
            font.pixelSize: 64
            font.weight: Font.Light
            color: lockScreenUi.fgPrimary
        }

        Text {
            Layout.alignment: Qt.AlignHCenter
            Layout.bottomMargin: 16
            text: Qt.formatDate(lockScreenUi.now, "dddd, d MMMM")
            font.pixelSize: 16
            font.weight: Font.Medium
            color: lockScreenUi.fgSecondary
        }

        // Circular GRID OS User Avatar
        Rectangle {
            Layout.alignment: Qt.AlignHCenter
            Layout.preferredWidth: 96
            Layout.preferredHeight: 96
            radius: 48
            color: lockScreenUi.pillBg
            border.width: 2
            border.color: lockScreenUi.accentColor
            clip: true

            Image {
                anchors.fill: parent
                source: kscreenlocker_userImage !== ""
                        ? "file://" + kscreenlocker_userImage.split("/").map(encodeURIComponent).join("/")
                        : ""
                visible: status === Image.Ready
                fillMode: Image.PreserveAspectCrop
            }

            Kirigami.Icon {
                anchors.centerIn: parent
                width: 48
                height: 48
                source: "user-identity"
                visible: kscreenlocker_userImage === ""
            }
        }

        Text {
            Layout.alignment: Qt.AlignHCenter
            text: kscreenlocker_userName || "GRID OS"
            font.pixelSize: 22
            font.weight: Font.DemiBold
            color: lockScreenUi.fgPrimary
        }

        // Material You Pill Password Input with Inline Arrow Submit Button
        Item {
            Layout.alignment: Qt.AlignHCenter
            Layout.preferredWidth: 320
            Layout.preferredHeight: 48

            Rectangle {
                id: passwordPill
                width: parent.width
                height: parent.height
                radius: 24
                color: lockScreenUi.pillBg
                border.width: passwordField.activeFocus ? 2 : 1
                border.color: passwordField.activeFocus ? lockScreenUi.accentColor : lockScreenUi.pillBorder

                RowLayout {
                    anchors.fill: parent
                    anchors.leftMargin: 18
                    anchors.rightMargin: 6
                    spacing: 8

                    QQC2.TextField {
                        id: passwordField
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        echoMode: TextInput.Password
                        placeholderText: "Enter password"
                        placeholderTextColor: lockScreenUi.fgSecondary
                        color: lockScreenUi.fgPrimary
                        font.pixelSize: 15
                        verticalAlignment: Text.AlignVCenter
                        background: Item {}
                        focus: true
                        enabled: !authenticator.graceLocked
                        onAccepted: lockScreenUi.submitPassword()
                    }

                    Rectangle {
                        Layout.preferredWidth: 36
                        Layout.preferredHeight: 36
                        radius: 18
                        color: submitMa.containsMouse ? Qt.lighter(lockScreenUi.accentColor, 1.1) : lockScreenUi.accentColor

                        Kirigami.Icon {
                            anchors.centerIn: parent
                            width: 18
                            height: 18
                            source: "go-next"
                            isMask: true
                            color: "#202124"
                        }

                        MouseArea {
                            id: submitMa
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: lockScreenUi.submitPassword()
                        }
                    }
                }
            }
        }

        // Caps Lock / Error Status Pill
        Text {
            Layout.alignment: Qt.AlignHCenter
            visible: capsLockState.locked || root.notification.length > 0
            text: {
                var parts = [];
                if (capsLockState.locked) parts.push("Caps Lock is on");
                if (root.notification) parts.push(root.notification);
                return parts.join(" · ");
            }
            font.pixelSize: 13
            font.weight: Font.Medium
            color: "#f28b82"
        }
    }

    // Bottom GRID OS Pill Footer (Left: Sleep / Switch User · Right: Clock Pill)
    RowLayout {
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        anchors.margins: 24
        spacing: 12

        component FooterPill: Rectangle {
            id: fpill
            property string iconName: ""
            property string label: ""
            signal clicked()
            Layout.preferredHeight: 38
            Layout.preferredWidth: fpRow.implicitWidth + 28
            radius: 19
            color: fpMa.containsMouse ? lockScreenUi.pillHover : lockScreenUi.pillBg
            border.width: 1
            border.color: lockScreenUi.pillBorder

            RowLayout {
                id: fpRow
                anchors.centerIn: parent
                spacing: 8
                Kirigami.Icon {
                    source: fpill.iconName
                    Layout.preferredWidth: 18
                    Layout.preferredHeight: 18
                    isMask: true
                    color: lockScreenUi.fgPrimary
                }
                Text {
                    text: fpill.label
                    font.pixelSize: 13
                    font.weight: Font.Medium
                    color: lockScreenUi.fgPrimary
                }
            }

            MouseArea {
                id: fpMa
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: fpill.clicked()
            }
        }

        FooterPill {
            iconName: "system-suspend"
            label: "Sleep"
            visible: sessionManagement.canSuspend
            onClicked: sessionManagement.suspend()
        }

        FooterPill {
            iconName: "system-switch-user"
            label: "Switch user"
            visible: sessionManagement.canSwitchUser
            onClicked: sessionManagement.switchUser()
        }

        Item { Layout.fillWidth: true }

        // Bottom-Right GRID OS Status Pill
        Rectangle {
            Layout.preferredHeight: 38
            Layout.preferredWidth: statusTxt.implicitWidth + 30
            radius: 19
            color: lockScreenUi.pillBg
            border.width: 1
            border.color: lockScreenUi.pillBorder

            Text {
                id: statusTxt
                anchors.centerIn: parent
                text: Qt.formatDate(lockScreenUi.now, "d MMM") + "  ·  " + Qt.formatTime(lockScreenUi.now, "HH:mm")
                font.pixelSize: 13
                font.weight: Font.DemiBold
                color: lockScreenUi.fgPrimary
            }
        }
    }
}
