import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.components as PlasmaComponents
PlasmoidItem {
    preferredRepresentation: fullRepresentation
    fullRepresentation: PlasmaComponents.Label {
        text: "ElTo Classic"
        font.bold: true
        verticalAlignment: Text.AlignVCenter
        leftPadding: 6
        rightPadding: 14
        Accessible.name: text
        Layout.minimumWidth: implicitWidth
    }
}
