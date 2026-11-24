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
    color: "#0F161A"

    property string accent: "#2EC4B6"
    property string accentLight: "#3DDC97"
    property string panelBg: "#E617242B"
    property string textCol: "#DEEBE7"

    Image {
        anchors.fill: parent
        source: "Background.png"
        fillMode: Image.PreserveAspectCrop
    }

    ColumnLayout {
        anchors.centerIn: parent
        spacing: 18
        width: 380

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
            color: "#7F969B"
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
                        color: "#1A262D"
                        radius: 8
                        border.color: userBox.activeFocus ? root.accentLight : "#2E4A54"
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
                    placeholderTextColor: "#7F969B"
                    background: Rectangle {
                        color: "#1A262D"
                        radius: 8
                        border.color: password.activeFocus ? root.accentLight : "#2E4A54"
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
                        color: "#1A262D"
                        radius: 8
                        border.color: sessionBox.activeFocus ? root.accentLight : "#2E4A54"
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
                        color: parent.down ? "#20968C" : root.accent
                        radius: 8
                    }
                    contentItem: Text {
                        text: parent.text
                        color: "#0F161A"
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
                contentItem: Text { text: parent.text; color: "#7F969B" }
                background: Item {}
            }
            Button {
                text: textConstants.reboot
                flat: true
                onClicked: sddm.reboot()
                contentItem: Text { text: parent.text; color: "#7F969B" }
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
