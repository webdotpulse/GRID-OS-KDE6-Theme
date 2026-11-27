import QtQuick
import org.kde.plasma.configuration

ConfigModel {
    ConfigCategory {
        name: "Layout & Appearance"
        icon: "preferences-desktop-theme"
        source: "ConfigGeneral.qml"
    }
    ConfigCategory {
        name: "Behavior & Search"
        icon: "system-search"
        source: "ConfigBehavior.qml"
    }
}
