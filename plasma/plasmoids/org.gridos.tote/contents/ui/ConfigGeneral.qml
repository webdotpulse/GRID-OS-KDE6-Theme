import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property alias cfg_showIndicatorDot: dotCheck.checked
    property alias cfg_screenshotsDir: shotsField.text
    property alias cfg_downloadsDir: dlField.text
    property alias cfg_maxCaptures: maxCapSpin.value
    property alias cfg_maxDownloads: maxDlSpin.value

    property var cfg_pinnedFiles
    property var cfg_pinnedFilesDefault
    property var cfg_showIndicatorDotDefault
    property var cfg_screenshotsDirDefault
    property var cfg_downloadsDirDefault
    property var cfg_maxCapturesDefault
    property var cfg_maxDownloadsDefault

    Kirigami.FormLayout {
        QQC2.CheckBox {
            id: dotCheck
            Kirigami.FormData.label: "Shelf badge:"
            text: "Show accent indicator dot when Tote has unseen files"
        }

        QQC2.SpinBox {
            id: maxCapSpin
            Kirigami.FormData.label: "Recent captures shown:"
            from: 2
            to: 12
        }

        QQC2.SpinBox {
            id: maxDlSpin
            Kirigami.FormData.label: "Recent downloads shown:"
            from: 2
            to: 15
        }

        QQC2.TextField {
            id: shotsField
            Kirigami.FormData.label: "Screenshots folder:"
            placeholderText: "Auto-detect (Spectacle / Pictures)"
            Layout.fillWidth: true
        }

        QQC2.TextField {
            id: dlField
            Kirigami.FormData.label: "Downloads folder:"
            placeholderText: "Auto-detect (~/Downloads)"
            Layout.fillWidth: true
        }
    }
}
