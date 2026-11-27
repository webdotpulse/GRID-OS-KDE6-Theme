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

    // Suppress Plasma 6 KCM warnings for shared main.xml keys & *Default properties
    property var cfg_favoriteApps
    property var cfg_favoriteAppsDefault
    property var cfg_favoritesPortedToKAstats
    property var cfg_favoritesPortedToKAstatsDefault
    property var cfg_popupWidthDefault
    property var cfg_popupHeightDefault
    property var cfg_gridColumnsDefault
    property var cfg_iconSizeDefault
    property var cfg_adaptiveCirclesDefault
    property var cfg_labelLinesDefault
    property var cfg_showRecentAppsDefault
    property var cfg_maxRecentAppsDefault
    property var cfg_showCategoriesDefault
    property var cfg_showFooterDefault
    property var cfg_defaultTab
    property var cfg_defaultTabDefault
    property var cfg_sortAlphabetical
    property var cfg_sortAlphabeticalDefault
    property var cfg_closeOnLaunch
    property var cfg_closeOnLaunchDefault
    property var cfg_enableKRunner
    property var cfg_enableKRunnerDefault
    property var cfg_searchPlaceholder
    property var cfg_searchPlaceholderDefault
    property var cfg_buttonStyle
    property var cfg_buttonStyleDefault
    property var cfg_customIconName
    property var cfg_customIconNameDefault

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
