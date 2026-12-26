// ElTo Classic launcher: one soft card - favorites, all apps, search, session.
// Built on the same kicker models as the stock launcher; no Plasma branding.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PC3
import org.kde.plasma.extras as PlasmaExtras
import org.kde.kirigami as Kirigami
import org.kde.kitemmodels as KItemModels
import org.kde.plasma.private.kicker as Kicker

PlasmoidItem {
    id: launcher

    Plasmoid.icon: "elto"
    Plasmoid.hideOnWindowDeactivate: true
    Plasmoid.status: PlasmaCore.Types.ActiveStatus

    Kicker.RootModel {
        id: rootModel
        autoPopulate: true
        appletInterface: launcher
        appNameFormat: 0
        flat: true
        sorted: true
        showSeparators: false
        showTopLevelItems: false
        showAllApps: true
        showAllAppsCategorized: false
        showRecentApps: false
        showRecentDocs: false
        showPowerSession: false
        showFavoritesPlaceholder: false
        Component.onCompleted: {
            favoritesModel.initForClient("org.elto.launcher.favorites.instance-" + Plasmoid.id)
            if (favoritesModel.count < 1) {
                favoritesModel.portOldFavorites([
                    "applications:org.kde.dolphin.desktop",
                    "applications:firefox.desktop",
                    "applications:org.kde.konsole.desktop",
                    "applications:org.kde.kate.desktop",
                    "applications:org.elto.ControlCenter.desktop"
                ])
            }
        }
    }

    property var allAppsModel: null
    function refreshApps() {
        allAppsModel = rootModel.modelForRow(1)
        searchProxy.sourceModel = allAppsModel
    }
    Connections {
        target: rootModel
        function onRefreshed() { launcher.refreshApps() }
    }
    Component.onCompleted: refreshApps()

    KItemModels.KSortFilterProxyModel {
        id: searchProxy
        sourceModel: null
        filterRoleName: "display"
        filterCaseSensitivity: Qt.CaseInsensitive
        filterString: searchField.text
        function trigger(row, actionId, argument) {
            const sourceIndex = mapToSource(this.index(row, 0));
            return sourceModel.trigger(sourceIndex.row, actionId, argument);
        }
    }

    Kicker.SystemModel {
        id: systemModel
        favoritesModel: rootModel.systemFavoritesModel
    }

    compactRepresentation: MouseArea {
        implicitWidth: Kirigami.Units.gridUnit * 2
        implicitHeight: Kirigami.Units.gridUnit * 2
        onClicked: launcher.expanded = !launcher.expanded
        Kirigami.Icon {
            anchors.fill: parent
            anchors.margins: 4
            source: "elto"
        }
    }

    component AppGrid: GridView {
        id: grid
        property bool big: false
        cellWidth: Math.max(96, Math.floor(width / Math.max(1, Math.floor(width / (big ? 108 : 112)))))
        cellHeight: big ? 92 : 94
        clip: true
        boundsBehavior: Flickable.StopAtBounds
        delegate: Item {
            width: grid.cellWidth
            height: grid.cellHeight
            Rectangle {
                anchors.fill: parent
                anchors.margins: 3
                radius: 10
                color: hoverHandler.hovered ? "#dce8cc" : "transparent"
                HoverHandler { id: hoverHandler }
            }
            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 6
                spacing: 2
                Kirigami.Icon {
                    Layout.alignment: Qt.AlignHCenter
                    Layout.preferredWidth: grid.big ? 44 : 40
                    Layout.preferredHeight: grid.big ? 44 : 40
                    source: model.decoration
                    fallback: "application-x-executable"
                }
                PC3.Label {
                    Layout.fillWidth: true
                    horizontalAlignment: Text.AlignHCenter
                    text: model.display
                    elide: Text.ElideRight
                    maximumLineCount: 2
                    wrapMode: Text.WordWrap
                    font.pointSize: Kirigami.Theme.smallFont.pointSize
                }
            }
            MouseArea {
                anchors.fill: parent
                onClicked: {
                    if (grid.model.trigger && grid.model.trigger(index, "", null)) {
                        launcher.expanded = false
                    }
                }
            }
        }
    }

    fullRepresentation: FocusScope {
        implicitWidth: Kirigami.Units.gridUnit * 34
        implicitHeight: Kirigami.Units.gridUnit * 30
        focus: true

        ColumnLayout {
            anchors.fill: parent
            anchors.margins: Kirigami.Units.largeSpacing
            spacing: Kirigami.Units.smallSpacing

            RowLayout {
                Layout.fillWidth: true
                spacing: Kirigami.Units.smallSpacing
                Kirigami.Icon {
                    source: "elto"
                    Layout.preferredWidth: 30
                    Layout.preferredHeight: 30
                }
                ColumnLayout {
                    spacing: 0
                    PC3.Label {
                        text: "ElTo"
                        font.bold: true
                        font.pointSize: Kirigami.Theme.defaultFont.pointSize + 2
                    }
                    PC3.Label {
                        text: "The mint home"
                        opacity: 0.65
                        font.pointSize: Kirigami.Theme.smallFont.pointSize
                    }
                }
                Item { Layout.fillWidth: true }
                PC3.TextField {
                    id: searchField
                    Layout.preferredWidth: Kirigami.Units.gridUnit * 13
                    placeholderText: "Search applications..."
                    focus: true
                    onAccepted: {
                        if (searchProxy.count > 0 && searchProxy.trigger(0, "", null)) {
                            launcher.expanded = false
                        }
                    }
                }
            }

            PlasmaExtras.Heading {
                level: 5
                text: "Favorites"
                opacity: 0.7
                visible: searchField.text === ""
            }
            AppGrid {
                Layout.fillWidth: true
                Layout.preferredHeight: cellHeight
                big: true
                visible: searchField.text === ""
                model: rootModel.favoritesModel
                interactive: false
            }

            PlasmaExtras.Heading {
                level: 5
                text: "All applications"
                opacity: 0.7
                visible: searchField.text === ""
            }
            AppGrid {
                Layout.fillWidth: true
                Layout.fillHeight: true
                visible: searchField.text === ""
                model: launcher.allAppsModel
            }

            AppGrid {
                Layout.fillWidth: true
                Layout.fillHeight: true
                visible: searchField.text !== ""
                model: searchProxy
            }
            PC3.Label {
                Layout.fillWidth: true
                visible: searchField.text !== "" && searchProxy.count === 0
                horizontalAlignment: Text.AlignHCenter
                text: "Nothing found for '" + searchField.text + "'"
                opacity: 0.65
            }

            Rectangle {
                Layout.fillWidth: true
                height: 1
                color: "#c1ccb6"
            }
            RowLayout {
                Layout.fillWidth: true
                PC3.Label {
                    text: "Classic world"
                    opacity: 0.55
                    font.pointSize: Kirigami.Theme.smallFont.pointSize
                }
                Item { Layout.fillWidth: true }
                Repeater {
                    model: systemModel
                    delegate: Rectangle {
                        width: 34
                        height: 34
                        radius: 8
                        color: sessionHover.hovered ? "#dce8cc" : "transparent"
                        HoverHandler { id: sessionHover }
                        Kirigami.Icon {
                            anchors.centerIn: parent
                            width: 20
                            height: 20
                            source: model.decoration
                            PC3.ToolTip.text: model.display
                            PC3.ToolTip.visible: sessionHover.hovered
                        }
                        MouseArea {
                            anchors.fill: parent
                            onClicked: {
                                if (systemModel.trigger(index, "", null)) {
                                    launcher.expanded = false
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
