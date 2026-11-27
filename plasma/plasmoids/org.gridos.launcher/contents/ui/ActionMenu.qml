import QtQuick
import org.kde.plasma.extras as PlasmaExtras

Item {
    id: menuRoot

    property QtObject menu
    property Item visualParent
    property var actionList: []
    property bool opened: menu ? (menu.status !== PlasmaExtras.Menu.Closed) : false

    signal actionClicked(string actionId, var actionArgument)

    function openMenu(parentItem, items, x, y) {
        if (menu) {
            menu.destroy();
            menu = null;
        }
        if (!items || items.length === 0) {
            return;
        }
        visualParent = parentItem;
        actionList = items;
        menu = menuComponent.createObject(menuRoot);
        fillMenu(menu, items);
        if (x !== undefined && y !== undefined) {
            menu.open(x, y);
        } else {
            menu.open();
        }
    }

    function fillMenu(targetMenu, items) {
        for (var i = 0; i < items.length; ++i) {
            var item = items[i];
            if (!item) continue;
            if (item.subActions && item.subActions.length > 0) {
                var sub = subMenuComponent.createObject(targetMenu, { "actionItem": item });
                fillMenu(sub.submenu, item.subActions);
            } else {
                menuItemComponent.createObject(targetMenu, { "actionItem": item });
            }
        }
    }

    Component {
        id: menuComponent
        PlasmaExtras.Menu {
            visualParent: menuRoot.visualParent
        }
    }

    Component {
        id: subMenuComponent
        PlasmaExtras.MenuItem {
            id: subItem
            property var actionItem
            text: actionItem.text ? actionItem.text : ""
            icon: actionItem.icon ? actionItem.icon : null
            property PlasmaExtras.Menu submenu: PlasmaExtras.Menu {
                visualParent: subItem.action
            }
        }
    }

    Component {
        id: menuItemComponent
        PlasmaExtras.MenuItem {
            property var actionItem
            text: actionItem.text ? actionItem.text : ""
            enabled: actionItem.type !== "title" && ("enabled" in actionItem ? actionItem.enabled : true)
            separator: actionItem.type === "separator"
            section: actionItem.type === "title"
            icon: actionItem.icon ? actionItem.icon : null
            checkable: actionItem.checkable ? actionItem.checkable : false
            checked: actionItem.checked ? actionItem.checked : false
            onClicked: {
                menuRoot.actionClicked(actionItem.actionId || "", actionItem.actionArgument);
            }
        }
    }
}
