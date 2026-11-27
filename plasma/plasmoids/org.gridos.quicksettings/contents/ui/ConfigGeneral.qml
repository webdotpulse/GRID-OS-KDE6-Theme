import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property alias cfg_use24Hour: hour24Check.checked
    property alias cfg_showDate: showDateCheck.checked
    property alias cfg_showStatusIcons: showIconsCheck.checked
    property alias cfg_showAccentPicker: showAccentCheck.checked
    property alias cfg_raiseMaxVolume: maxVolCheck.checked

    property var cfg_use24HourDefault
    property var cfg_showDateDefault
    property var cfg_showStatusIconsDefault
    property var cfg_showAccentPickerDefault
    property var cfg_raiseMaxVolumeDefault

    Kirigami.FormLayout {
        QQC2.CheckBox {
            id: hour24Check
            Kirigami.FormData.label: "Clock:"
            text: "Use 24-hour clock format"
        }
        QQC2.CheckBox {
            id: showDateCheck
            text: "Show compact date beside time"
        }
        QQC2.CheckBox {
            id: showIconsCheck
            Kirigami.FormData.label: "Shelf capsule:"
            text: "Show Wi-Fi & Volume icons inside pill"
        }
        QQC2.CheckBox {
            id: showAccentCheck
            Kirigami.FormData.label: "Quick Settings:"
            text: "Show Material You accent color dots"
        }
        QQC2.CheckBox {
            id: maxVolCheck
            Kirigami.FormData.label: "Audio:"
            text: "Raise maximum volume to 150% (over-amplification)"
        }
    }
}
