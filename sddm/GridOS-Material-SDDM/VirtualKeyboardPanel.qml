import QtQuick
import QtQuick.VirtualKeyboard as QtVK

// Embedded Qt Virtual Keyboard panel for SDDM.
// Embedding InputPanel inside the QML scene prevents Qt VirtualKeyboard from
// spawning a giant fullscreen desktop popup window on ultrawide monitors when
// the password field receives focus. Hidden by default; toggled via the shelf pill.
QtVK.InputPanel {
    id: inputPanel
    property bool activated: false
    active: activated && Qt.inputMethod.visible
    visible: active
    width: Math.min(parent ? parent.width - 80 : 960, 960)
    anchors.horizontalCenter: parent ? parent.horizontalCenter : undefined
    y: active ? ((parent ? parent.height : 1080) - height - 76) : (parent ? parent.height : 1080)
    opacity: active ? 1.0 : 0.0

    Behavior on opacity {
        NumberAnimation { duration: 180; easing.type: Easing.OutCubic }
    }
    Behavior on y {
        NumberAnimation { duration: 200; easing.type: Easing.OutCubic }
    }
}
