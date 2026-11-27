import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import Qt5Compat.GraphicalEffects

Item {
    id: root
    width: 1920
    height: 1080

    readonly property bool softwareRendering: GraphicsInfo.api === GraphicsInfo.Software
    property int userIndex: userModel.lastIndex >= 0 ? userModel.lastIndex : 0
    property int sessionIndex: sessionModel.lastIndex >= 0 ? sessionModel.lastIndex : 0
    property string errorText: ""
    property bool loggingIn: false
    property bool loginSucceeded: false
    property bool showPassword: false

    readonly property color accentColor: config.accentColor || "#8ab4f8"
    readonly property color surfaceColor: config.surfaceColor || "#202124"
    readonly property color textColor: config.textColor || "#e8eaed"
    readonly property string fontFamily: config.displayFont || "Roboto"

    // Reactive named-role access to SDDM userModel (immune to role-offset differences)
    Instantiator {
        id: usersProxy
        model: userModel
        delegate: QtObject {
            required property string name
            required property string realName
            required property string icon
        }
    }

    // Reactive named-role access to SDDM sessionModel
    Instantiator {
        id: sessionsProxy
        model: sessionModel
        delegate: QtObject {
            required property string name
        }
    }

    readonly property QtObject activeUserObj: (userIndex >= 0 && userIndex < usersProxy.count)
                                              ? usersProxy.objectAt(userIndex) : null
    readonly property QtObject activeSessionObj: (sessionIndex >= 0 && sessionIndex < sessionsProxy.count)
                                                 ? sessionsProxy.objectAt(sessionIndex) : null

    readonly property string currentUserName: {
        if (activeUserObj && activeUserObj.name) return activeUserObj.name;
        if (userModel.lastUser) return userModel.lastUser;
        if (userModel.count > 0) {
            return userModel.data(userModel.index(userIndex, 0), Qt.UserRole + 1) || "";
        }
        return "";
    }

    readonly property string currentUserRealName: {
        if (activeUserObj && activeUserObj.realName && activeUserObj.realName.length > 0) {
            return activeUserObj.realName;
        }
        if (currentUserName.length > 0) return currentUserName;
        return "User";
    }

    readonly property string currentUserAvatarUrl: {
        var raw = "";
        if (activeUserObj && activeUserObj.icon) {
            raw = activeUserObj.icon;
        } else if (userModel.count > 0) {
            raw = userModel.data(userModel.index(userIndex, 0), Qt.UserRole + 4) || "";
        }
        if (!raw || raw.length === 0) return "";
        if (raw.indexOf("://") !== -1) return raw;
        if (raw.charAt(0) === "/") return "file://" + raw;
        return raw;
    }

    readonly property string currentSessionLabel: {
        if (activeSessionObj && activeSessionObj.name && activeSessionObj.name.length > 0) {
            return activeSessionObj.name;
        }
        if (sessionModel.count > 0) {
            return sessionModel.data(sessionModel.index(sessionIndex, 0), Qt.DisplayRole) || "Plasma";
        }
        return "Plasma";
    }

    readonly property bool capsLockOn: (typeof keyboard !== "undefined" && keyboard !== null && keyboard.capsLock === true)

    function submitLogin() {
        if (loggingIn || currentUserName.length === 0) return;
        errorText = "";
        loggingIn = true;
        if (vkLoader.item) vkLoader.item.activated = false;
        Qt.inputMethod.hide();
        sddm.login(currentUserName, passwordField.text, sessionIndex);
    }

    function toggleVirtualKeyboard() {
        if (vkLoader.status !== Loader.Ready || !vkLoader.item) return;
        var next = !vkLoader.item.activated;
        vkLoader.item.activated = next;
        passwordField.forceActiveFocus();
        if (next) {
            Qt.inputMethod.show();
        } else {
            Qt.inputMethod.hide();
        }
    }

    Connections {
        target: sddm
        function onLoginFailed() {
            loggingIn = false;
            loginSucceeded = false;
            errorText = "Password couldn't be verified. Please try again.";
            passwordField.text = "";
            shakeAnim.start();
            passwordField.forceActiveFocus();
        }
        function onLoginSucceeded() {
            errorText = "";
            loginSucceeded = true;
        }
    }

    // Solid fallback base matching GRID OS Dark KSplash (#202124) for seamless handoff
    Rectangle {
        anchors.fill: parent
        color: surfaceColor
    }

    // Blurred GRID OS Material You Wallpaper Background (with safe software-rendering fallback)
    Image {
        id: bgImage
        anchors.fill: parent
        source: config.background || "background.png"
        fillMode: Image.PreserveAspectCrop
        smooth: true
        visible: root.softwareRendering
    }

    FastBlur {
        anchors.fill: bgImage
        source: bgImage
        radius: 56
        visible: !root.softwareRendering && bgImage.status === Image.Ready
    }

    // Frosted GRID OS Dim Scrim
    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            GradientStop { position: 0.0; color: Qt.rgba(0.07, 0.08, 0.11, root.softwareRendering ? 0.50 : 0.34) }
            GradientStop { position: 0.5; color: Qt.rgba(0.07, 0.08, 0.11, root.softwareRendering ? 0.58 : 0.44) }
            GradientStop { position: 1.0; color: Qt.rgba(0.07, 0.08, 0.11, root.softwareRendering ? 0.68 : 0.56) }
        }
    }

    // Top subtle GRID OS lock badge
    RowLayout {
        anchors.top: parent.top
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.topMargin: 28
        spacing: 8
        opacity: root.loginSucceeded ? 0.0 : 0.88
        Behavior on opacity { NumberAnimation { duration: 180 } }

        Rectangle {
            Layout.preferredWidth: 8
            Layout.preferredHeight: 8
            radius: 4
            color: accentColor
        }
        Text {
            text: "GRID OS · KDE Plasma 6"
            font.family: fontFamily
            font.pixelSize: 13
            font.weight: Font.Medium
            color: textColor
        }
    }

    // Center GRID OS Sign-In Pod
    ColumnLayout {
        id: signInPod
        anchors.centerIn: parent
        anchors.verticalCenterOffset: (vkLoader.item && vkLoader.item.active) ? -140 : -24
        spacing: 18
        width: 340
        opacity: root.loginSucceeded ? 0.0 : 1.0

        Behavior on anchors.verticalCenterOffset { NumberAnimation { duration: 200; easing.type: Easing.OutCubic } }
        Behavior on opacity { NumberAnimation { duration: 180 } }

        // Circular User Avatar (click to cycle users if multiple)
        Item {
            Layout.alignment: Qt.AlignHCenter
            Layout.preferredWidth: 112
            Layout.preferredHeight: 112

            Rectangle {
                anchors.fill: parent
                radius: 56
                color: Qt.rgba(1, 1, 1, 0.14)
                border.width: 2
                border.color: Qt.rgba(1, 1, 1, 0.38)
            }

            Image {
                id: avatarImg
                anchors.fill: parent
                anchors.margins: 4
                source: root.currentUserAvatarUrl
                fillMode: Image.PreserveAspectCrop
                asynchronous: true
                smooth: true
                visible: false
            }

            Rectangle {
                id: avatarMask
                anchors.fill: avatarImg
                radius: width / 2
                visible: false
            }

            OpacityMask {
                anchors.fill: avatarImg
                source: avatarImg
                maskSource: avatarMask
                visible: !root.softwareRendering && avatarImg.status === Image.Ready
            }

            // Software-rendering safe clipped avatar fallback
            Rectangle {
                anchors.fill: avatarImg
                radius: width / 2
                clip: true
                color: "transparent"
                visible: root.softwareRendering && avatarImg.status === Image.Ready
                Image {
                    anchors.fill: parent
                    source: root.currentUserAvatarUrl
                    fillMode: Image.PreserveAspectCrop
                    smooth: true
                }
            }

            // Fallback Material Initial Circle
            Rectangle {
                anchors.fill: avatarImg
                radius: width / 2
                color: "#1a73e8"
                visible: avatarImg.status !== Image.Ready

                Text {
                    anchors.centerIn: parent
                    text: root.currentUserRealName.length > 0 ? root.currentUserRealName.charAt(0).toUpperCase() : "U"
                    font.family: fontFamily
                    font.pixelSize: 42
                    font.weight: Font.Medium
                    color: "#ffffff"
                }
            }

            MouseArea {
                anchors.fill: parent
                cursorShape: userModel.count > 1 ? Qt.PointingHandCursor : Qt.ArrowCursor
                onClicked: {
                    if (userModel.count > 1) {
                        userIndex = (userIndex + 1) % userModel.count;
                        passwordField.forceActiveFocus();
                    }
                }
            }
        }

        // User Display Name
        Text {
            Layout.alignment: Qt.AlignHCenter
            text: root.currentUserRealName
            font.family: fontFamily
            font.pixelSize: 24
            font.weight: Font.Medium
            color: "#ffffff"
        }

        // GRID OS Material You Pill Password Input + Visibility Toggle + Inline Submit Circle
        Item {
            Layout.alignment: Qt.AlignHCenter
            Layout.preferredWidth: 316
            Layout.preferredHeight: 46

            SequentialAnimation {
                id: shakeAnim
                NumberAnimation { target: passwordPill; property: "x"; to: -10; duration: 55 }
                NumberAnimation { target: passwordPill; property: "x"; to: 10; duration: 55 }
                NumberAnimation { target: passwordPill; property: "x"; to: -6; duration: 50 }
                NumberAnimation { target: passwordPill; property: "x"; to: 6; duration: 50 }
                NumberAnimation { target: passwordPill; property: "x"; to: 0; duration: 45 }
            }

            Rectangle {
                id: passwordPill
                width: parent.width
                height: parent.height
                radius: 23
                color: Qt.rgba(0.13, 0.14, 0.16, 0.84)
                border.width: passwordField.activeFocus ? 2 : 1
                border.color: passwordField.activeFocus ? accentColor : Qt.rgba(1, 1, 1, 0.24)

                RowLayout {
                    anchors.fill: parent
                    anchors.leftMargin: 18
                    anchors.rightMargin: 6
                    spacing: 6

                    QQC2.TextField {
                        id: passwordField
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        echoMode: root.showPassword ? TextInput.Normal : TextInput.Password
                        placeholderText: "Enter your password"
                        placeholderTextColor: Qt.rgba(1, 1, 1, 0.55)
                        color: "#ffffff"
                        selectedTextColor: "#202124"
                        selectionColor: accentColor
                        font.family: fontFamily
                        font.pixelSize: 14
                        verticalAlignment: Text.AlignVCenter
                        background: Item {}
                        focus: true
                        Keys.onReturnPressed: submitLogin()
                        Keys.onEnterPressed: submitLogin()
                    }

                    // Subtle password reveal pill
                    Rectangle {
                        Layout.preferredWidth: 28
                        Layout.preferredHeight: 28
                        radius: 14
                        color: eyeMouse.containsMouse ? Qt.rgba(1, 1, 1, 0.12) : "transparent"

                        Text {
                            anchors.centerIn: parent
                            text: root.showPassword ? "●" : "○"
                            font.family: fontFamily
                            font.pixelSize: 13
                            color: Qt.rgba(1, 1, 1, 0.72)
                        }

                        MouseArea {
                            id: eyeMouse
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                root.showPassword = !root.showPassword;
                                passwordField.forceActiveFocus();
                            }
                        }
                    }

                    Rectangle {
                        Layout.preferredWidth: 34
                        Layout.preferredHeight: 34
                        radius: 17
                        color: submitMouse.pressed ? Qt.darker(accentColor, 1.18) : (submitMouse.containsMouse ? Qt.lighter(accentColor, 1.08) : accentColor)

                        Text {
                            anchors.centerIn: parent
                            text: loggingIn ? "…" : "→"
                            font.family: fontFamily
                            font.pixelSize: 16
                            font.weight: Font.Bold
                            color: "#202124"
                        }

                        MouseArea {
                            id: submitMouse
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: submitLogin()
                        }
                    }
                }
            }
        }

        // Caps Lock / Error Message
        Text {
            Layout.alignment: Qt.AlignHCenter
            visible: errorText.length > 0 || root.capsLockOn
            text: {
                var parts = [];
                if (root.capsLockOn) parts.push("Caps Lock is on");
                if (errorText.length > 0) parts.push(errorText);
                return parts.join(" · ");
            }
            font.family: fontFamily
            font.pixelSize: 12
            font.weight: Font.Medium
            color: "#f28b82"
        }

        // User Switcher hint if multiple accounts
        Text {
            Layout.alignment: Qt.AlignHCenter
            visible: userModel.count > 1
            text: "Click avatar to switch account (" + (userIndex + 1) + "/" + userModel.count + ")"
            font.family: fontFamily
            font.pixelSize: 12
            color: Qt.rgba(1, 1, 1, 0.65)
        }
    }

    // Embedded Virtual Keyboard Loader: captures Qt VirtualKeyboard inside this
    // scene with activated=false by default so it NEVER opens a fullscreen popup
    // over the login UI when passwordField is focused.
    Loader {
        id: vkLoader
        anchors.fill: parent
        z: 10
        source: Qt.resolvedUrl("VirtualKeyboardPanel.qml")
    }

    // Bottom GRID OS Login Shelf
    Item {
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        height: 68
        z: 20
        opacity: root.loginSucceeded ? 0.0 : 1.0
        Behavior on opacity { NumberAnimation { duration: 180 } }

        // Bottom-left GRID OS action pills (Shut down, Restart, Sleep, Session, Keyboard)
        RowLayout {
            anchors.left: parent.left
            anchors.verticalCenter: parent.verticalCenter
            anchors.leftMargin: 24
            spacing: 10

            component ShelfPill: Rectangle {
                id: shelfPill
                property string label: ""
                property bool checked: false
                signal triggered()
                Layout.preferredHeight: 36
                Layout.preferredWidth: pillLbl.implicitWidth + 28
                implicitHeight: 36
                implicitWidth: pillLbl.implicitWidth + 28
                radius: 18
                color: shelfPill.checked
                       ? Qt.rgba(0.54, 0.71, 0.97, 0.30)
                       : (pillMa.pressed ? Qt.rgba(1, 1, 1, 0.24)
                          : (pillMa.containsMouse ? Qt.rgba(1, 1, 1, 0.16) : Qt.rgba(0.13, 0.14, 0.16, 0.70)))
                border.width: 1
                border.color: shelfPill.checked ? root.accentColor : Qt.rgba(1, 1, 1, 0.16)

                Text {
                    id: pillLbl
                    anchors.centerIn: parent
                    text: shelfPill.label
                    font.family: root.fontFamily
                    font.pixelSize: 13
                    font.weight: Font.Medium
                    color: "#e8eaed"
                }

                MouseArea {
                    id: pillMa
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: shelfPill.triggered()
                }
            }

            ShelfPill {
                label: "Shut down"
                visible: sddm.canPowerOff
                onTriggered: sddm.powerOff()
            }
            ShelfPill {
                label: "Restart"
                visible: sddm.canReboot
                onTriggered: sddm.reboot()
            }
            ShelfPill {
                label: "Sleep"
                visible: sddm.canSuspend
                onTriggered: sddm.suspend()
            }
            ShelfPill {
                label: "Session: " + root.currentSessionLabel
                visible: sessionModel.count > 0
                onTriggered: {
                    if (sessionModel.count > 0) {
                        sessionIndex = (sessionIndex + 1) % sessionModel.count;
                    }
                    passwordField.forceActiveFocus();
                }
            }
            ShelfPill {
                label: "Keyboard"
                visible: vkLoader.status === Loader.Ready
                checked: vkLoader.item ? vkLoader.item.active : false
                onTriggered: root.toggleVirtualKeyboard()
            }
        }

        // Bottom-right GRID OS Status Pill (Date & Time)
        Rectangle {
            anchors.right: parent.right
            anchors.verticalCenter: parent.verticalCenter
            anchors.rightMargin: 24
            height: 36
            width: clockRow.implicitWidth + 28
            radius: 18
            color: Qt.rgba(0.13, 0.14, 0.16, 0.74)
            border.width: 1
            border.color: Qt.rgba(1, 1, 1, 0.16)

            RowLayout {
                id: clockRow
                anchors.centerIn: parent
                spacing: 10

                Text {
                    id: dateText
                    font.family: fontFamily
                    font.pixelSize: 13
                    color: Qt.rgba(1, 1, 1, 0.78)
                }
                Rectangle {
                    Layout.preferredWidth: 1
                    Layout.preferredHeight: 14
                    color: Qt.rgba(1, 1, 1, 0.24)
                }
                Text {
                    id: timeText
                    font.family: fontFamily
                    font.pixelSize: 13
                    font.weight: Font.DemiBold
                    color: "#ffffff"
                }
            }

            Timer {
                interval: 1000
                running: true
                repeat: true
                triggeredOnStart: true
                onTriggered: {
                    var now = new Date();
                    timeText.text = Qt.formatTime(now, config.clockFormat || "HH:mm");
                    dateText.text = Qt.formatDate(now, config.dateFormat || "ddd, MMM d");
                }
            }
        }
    }

    // Seamless transition veil to GRID OS Dark splash (#202124) once credentials are accepted
    Rectangle {
        anchors.fill: parent
        z: 30
        color: surfaceColor
        opacity: root.loginSucceeded ? 1.0 : 0.0
        Behavior on opacity { NumberAnimation { duration: 220; easing.type: Easing.InOutQuad } }
    }

    Component.onCompleted: {
        passwordField.forceActiveFocus();
        Qt.inputMethod.hide();
    }
}
