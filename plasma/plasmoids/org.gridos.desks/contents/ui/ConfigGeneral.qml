import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property alias cfg_enabled: enabledCheck.checked
    property alias cfg_autoHideSingleDesk: autoHideCheck.checked
    property alias cfg_showAddButton: addBtnCheck.checked
    property alias cfg_labelStyle: labelCombo.currentIndex
    property alias cfg_maxDesks: maxSpin.value

    property var cfg_enabledDefault
    property var cfg_autoHideSingleDeskDefault
    property var cfg_showAddButtonDefault
    property var cfg_labelStyleDefault
    property var cfg_maxDesksDefault

    Kirigami.FormLayout {
        QQC2.CheckBox {
            id: enabledCheck
            Kirigami.FormData.label: "Visibility:"
            text: "Enable GRID OS Desks switcher on the Shelf"
        }

        QQC2.Label {
            text: "Tip: If disabled, you can re-enable GRID OS Desks anytime from Wallpaper & Style → Shelf & Widgets."
            font.pixelSize: 11
            opacity: 0.72
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
            Layout.maximumWidth: 420
        }

        QQC2.CheckBox {
            id: autoHideCheck
            Kirigami.FormData.label: "Auto-hide:"
            text: "Hide switcher automatically when only 1 Desk exists"
            enabled: enabledCheck.checked
        }

        QQC2.CheckBox {
            id: addBtnCheck
            Kirigami.FormData.label: "Quick add:"
            text: "Show '+' button to create a new Desk"
            enabled: enabledCheck.checked
        }

        QQC2.ComboBox {
            id: labelCombo
            Kirigami.FormData.label: "Desk labels:"
            enabled: enabledCheck.checked
            model: [
                "Auto ('Desk 1' when 1–2, compact numbers when 3+)",
                "Compact numbers (1, 2, 3…)",
                "KDE Virtual Desktop names"
            ]
        }

        QQC2.SpinBox {
            id: maxSpin
            Kirigami.FormData.label: "Maximum Desks:"
            enabled: enabledCheck.checked
            from: 2
            to: 10
        }
    }
}
