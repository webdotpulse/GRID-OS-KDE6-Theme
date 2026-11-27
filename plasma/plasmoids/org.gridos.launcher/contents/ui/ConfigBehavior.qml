import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property alias cfg_defaultTab: defaultTabCombo.currentIndex
    property alias cfg_sortAlphabetical: sortCheck.checked
    property alias cfg_closeOnLaunch: closeCheck.checked
    property alias cfg_enableKRunner: krunnerCheck.checked
    property alias cfg_searchPlaceholder: placeholderField.text
    property alias cfg_buttonStyle: buttonStyleCombo.currentIndex
    property alias cfg_customIconName: customIconField.text

    Kirigami.FormLayout {
        Kirigami.Separator {
            Kirigami.FormData.isSection: true
            Kirigami.FormData.label: "Behavior & Search"
        }

        QQC2.ComboBox {
            id: defaultTabCombo
            Kirigami.FormData.label: "Open launcher on:"
            model: [
                "All Apps",
                "Pinned Apps",
                "Remember last selected tab"
            ]
        }

        QQC2.CheckBox {
            id: sortCheck
            Kirigami.FormData.label: "App ordering:"
            text: "Sort applications alphabetically (A–Z)"
        }

        QQC2.CheckBox {
            id: closeCheck
            Kirigami.FormData.label: "After launch:"
            text: "Close launcher automatically when opening an app"
        }

        QQC2.CheckBox {
            id: krunnerCheck
            Kirigami.FormData.label: "Smart search:"
            text: "Include KRunner results (files, calculator, commands, bookmarks)"
        }

        QQC2.TextField {
            id: placeholderField
            Kirigami.FormData.label: "Search placeholder:"
            placeholderText: "Search your apps, files, and more..."
            Layout.fillWidth: true
        }

        Kirigami.Separator {
            Kirigami.FormData.isSection: true
            Kirigami.FormData.label: "Shelf Launcher Button"
        }

        QQC2.ComboBox {
            id: buttonStyleCombo
            Kirigami.FormData.label: "Button icon style:"
            model: [
                "GRID OS Everything Circle",
                "Material 9-Dot App Grid",
                "Search Magnifier",
                "Custom Icon Name"
            ]
        }

        QQC2.TextField {
            id: customIconField
            Kirigami.FormData.label: "Custom icon name:"
            placeholderText: "e.g. start-here-gridos, start-here-kde"
            visible: buttonStyleCombo.currentIndex === 3
            Layout.fillWidth: true
        }
    }
}
