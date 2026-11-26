import QtQuick
import QtQuick.Controls as QQC2

// SPIKE lock screen: password field, no import of org.kde.plasma.private.sessions. Not a design.
Item {
    id: root
    property bool locked: false
    property bool capsLockOn: false
    signal unlockRequested()

    Rectangle { anchors.fill: parent; color: "#efe9d8" }
    Column {
        anchors.centerIn: parent
        spacing: 14
        Text { text: "ElTo"; font.pixelSize: 56; font.family: "serif"; color: "#283a32"; anchors.horizontalCenter: parent.horizontalCenter }
        Text { text: "SPIKE LOCK SCREEN (not a design)"; font.pixelSize: 18; color: "#a05040"; anchors.horizontalCenter: parent.horizontalCenter }
        QQC2.TextField {
            id: pw
            width: 320
            echoMode: TextInput.Password
            placeholderText: "Password"
            enabled: !authenticator.busy
            Keys.onReturnPressed: authenticator.startAuthenticating()
            Keys.onEnterPressed: authenticator.startAuthenticating()
        }
        Text { id: note; text: ""; font.pixelSize: 18; color: "#a05040"; anchors.horizontalCenter: parent.horizontalCenter }
    }
    Connections {
        target: authenticator
        function onPromptForSecretChanged() { authenticator.respond(pw.text) }
        function onFailed() { note.text = "Unlocking failed"; pw.text = ""; console.log("SPIKELOCK failed") }
        function onSucceeded() { console.log("SPIKELOCK succeeded"); Qt.quit() }
        function onBusyChanged() { if (!authenticator.busy) pw.forceActiveFocus() }
    }
    Component.onCompleted: { pw.forceActiveFocus(); console.log("SPIKELOCK greeter qml loaded") }
}
