// ElTo SDDM theme. QML for sddm-greeter (Qt6 / SDDM >= 0.20).
// NOT boot-tested yet: first VM run must verify it renders (TESTING.md).
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import SddmComponents 2.0 as Sddm

Rectangle {
    id: root
    width: 1920
    height: 1080
    color: "#1E2E29"

    property string accent: "#2BAD9E"
    property string accentLight: "#64D6C6"
    property string panelBg: "#B3243833"
    property string textCol: "#F0F6F2"

    Image {
        anchors.fill: parent
        source: "Background.png"
        fillMode: Image.PreserveAspectCrop
    }

    ColumnLayout {
        anchors.centerIn: parent
        spacing: 18
        width: 380

        Image {
            Layout.alignment: Qt.AlignHCenter
            source: "elto-snail.png"
            sourceSize.width: 150
            sourceSize.height: 150
            fillMode: Image.PreserveAspectFit
        }

        Text {
            Layout.alignment: Qt.AlignHCenter
            text: "ElTo OS"
            color: root.textCol
            font.pixelSize: 42
            font.bold: true
        }

        Text {
            id: clock
            Layout.alignment: Qt.AlignHCenter
            color: "#9EB0A8"
            font.pixelSize: 18
            function refresh() {
                text = Qt.formatDateTime(new Date(), "dddd, d MMMM yyyy  hh:mm")
            }
            Component.onCompleted: refresh()
            Timer {
                interval: 30000
                running: true
                repeat: true
                onTriggered: clock.refresh()
            }
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: formCol.implicitHeight + 56
            radius: 16
            color: root.panelBg
            border.color: "#33FFFFFF"
            border.width: 1

            ColumnLayout {
                id: formCol
                anchors.fill: parent
                anchors.margins: 28
                spacing: 14

                ComboBox {
                    id: userBox
                    Layout.fillWidth: true
                    model: userModel
                    currentIndex: userModel.lastIndex
                    textRole: "name"
                    palette.text: root.textCol
                    background: Rectangle {
                        color: "#1A2A25"
                        radius: 8
                        border.color: userBox.activeFocus ? root.accentLight : "#3A544C"
                    }
                    contentItem: Text {
                        text: userBox.currentText
                        color: root.textCol
                        verticalAlignment: Text.AlignVCenter
                        leftPadding: 10
                    }
                }

                TextField {
                    id: password
                    Layout.fillWidth: true
                    echoMode: TextInput.Password
                    placeholderText: textConstants.password
                    color: root.textCol
                    placeholderTextColor: "#9EB0A8"
                    background: Rectangle {
                        color: "#1A2A25"
                        radius: 8
                        border.color: password.activeFocus ? root.accentLight : "#3A544C"
                    }
                    Keys.onReturnPressed: sddm.login(userBox.currentText, password.text, sessionBox.currentIndex)
                    Keys.onEnterPressed: sddm.login(userBox.currentText, password.text, sessionBox.currentIndex)
                }

                ComboBox {
                    id: sessionBox
                    Layout.fillWidth: true
                    model: sessionModel
                    currentIndex: sessionModel.lastIndex
                    textRole: "name"
                    background: Rectangle {
                        color: "#1A2A25"
                        radius: 8
                        border.color: sessionBox.activeFocus ? root.accentLight : "#3A544C"
                    }
                    contentItem: Text {
                        text: sessionBox.currentText
                        color: root.textCol
                        verticalAlignment: Text.AlignVCenter
                        leftPadding: 10
                    }
                }

                Button {
                    Layout.fillWidth: true
                    text: textConstants.login
                    onClicked: sddm.login(userBox.currentText, password.text, sessionBox.currentIndex)
                    background: Rectangle {
                        color: parent.down ? "#1F8A7D" : root.accent
                        radius: 8
                    }
                    contentItem: Text {
                        text: parent.text
                        color: "#1E2E29"
                        font.bold: true
                        horizontalAlignment: Text.AlignHCenter
                        verticalAlignment: Text.AlignVCenter
                    }
                }
            }
        }

        RowLayout {
            Layout.alignment: Qt.AlignHCenter
            spacing: 20
            Button {
                text: textConstants.shutdown
                flat: true
                onClicked: sddm.powerOff()
                contentItem: Text { text: parent.text; color: "#9EB0A8" }
                background: Item {}
            }
            Button {
                text: textConstants.reboot
                flat: true
                onClicked: sddm.reboot()
                contentItem: Text { text: parent.text; color: "#9EB0A8" }
                background: Item {}
            }
        }
    }

    Text {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 28
        width: parent.width - 48
        text: "I'm El. ElTo... somewhere"
        color: root.textCol
        horizontalAlignment: Text.AlignHCenter
        wrapMode: Text.WordWrap
        font.pixelSize: 20
    }

    Connections {
        target: sddm
        function onLoginFailed() {
            password.text = ""
            password.placeholderText = textConstants.loginFailed
        }
    }
}
