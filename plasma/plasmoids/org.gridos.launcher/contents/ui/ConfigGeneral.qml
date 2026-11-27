import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property alias cfg_popupWidth: widthSpin.value
    property alias cfg_popupHeight: heightSpin.value
    property alias cfg_gridColumns: columnsSpin.value
    property alias cfg_iconSize: iconSizeSpin.value
    property alias cfg_adaptiveCircles: adaptiveCheck.checked
    property alias cfg_labelLines: labelLinesSpin.value
    property alias cfg_showRecentApps: recentCheck.checked
    property alias cfg_maxRecentApps: maxRecentSpin.value
    property alias cfg_showCategories: categoriesCheck.checked
    property alias cfg_showFooter: footerCheck.checked

    Kirigami.FormLayout {
        Kirigami.Separator {
            Kirigami.FormData.isSection: true
            Kirigami.FormData.label: "Popup Window & Grid"
        }

        QQC2.SpinBox {
            id: widthSpin
            Kirigami.FormData.label: "Popup width (px):"
            from: 520
            to: 960
            stepSize: 20
        }

        QQC2.SpinBox {
            id: heightSpin
            Kirigami.FormData.label: "Popup height (px):"
            from: 460
            to: 860
            stepSize: 20
        }

        QQC2.SpinBox {
            id: columnsSpin
            Kirigami.FormData.label: "App grid columns:"
            from: 4
            to: 8
        }

        QQC2.SpinBox {
            id: iconSizeSpin
            Kirigami.FormData.label: "App icon size (px):"
            from: 36
            to: 64
            stepSize: 4
        }

        QQC2.SpinBox {
            id: labelLinesSpin
            Kirigami.FormData.label: "App name lines:"
            from: 1
            to: 2
        }

        QQC2.CheckBox {
            id: adaptiveCheck
            Kirigami.FormData.label: "Adaptive icons:"
            text: "Frame app & PWA icons in uniform GRID OS circular badges"
        }

        Kirigami.Separator {
            Kirigami.FormData.isSection: true
            Kirigami.FormData.label: "Visible Sections"
        }

        QQC2.CheckBox {
            id: recentCheck
            Kirigami.FormData.label: "Continue strip:"
            text: "Show recently used apps strip at top of launcher"
        }

        QQC2.SpinBox {
            id: maxRecentSpin
            Kirigami.FormData.label: "Max recent apps:"
            from: 3
            to: 8
            enabled: recentCheck.checked
        }

        QQC2.CheckBox {
            id: categoriesCheck
            Kirigami.FormData.label: "Category pills:"
            text: "Show All Apps, Pinned & category filter pills"
        }

        QQC2.CheckBox {
            id: footerCheck
            Kirigami.FormData.label: "Footer & power bar:"
            text: "Show bottom hints and Lock / Sleep / Restart / Power buttons"
        }
    }
}
