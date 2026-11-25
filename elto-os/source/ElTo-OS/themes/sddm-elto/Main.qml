// ElTo SDDM theme "P / Aurora rail" (approved concept, 14247144 + 14251544 +
// 14257457: P layout, aurora background, no giant numeral, snail signature).
// QML for sddm-greeter (Qt6 / SDDM >= 0.20). Real SDDM authentication kept.
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import SddmComponents 2.0 as Sddm

Rectangle {
    id: root
    width: 1920
    height: 1080
    color: "#101C1E"

    property string accent: "#2BAD9E"
    property string hi: "#F0F6F2"
    property string mut: "#A8BAB2"
    property string dim: "#82948C"

    Image {
        anchors.fill: parent
        source: "assets/aurora.png"
        fillMode: Image.PreserveAspectCrop
        smooth: true
    }

    // soft scrim so the rail stays readable over the scene
    Rectangle {
        anchors.left: parent.left
        anchors.top: parent.top
        anchors.bottom: parent.bottom
        width: parent.width * 0.46
        gradient: Gradient {
            orientation: Gradient.Horizontal
            GradientStop { position: 0.0; color: "#780D1614" }
            GradientStop { position: 0.6; color: "#380D1614" }
            GradientStop { position: 1.0; color: "transparent" }
        }
    }

    Column {
        id: rail
        anchors.left: parent.left
        anchors.leftMargin: 72
        anchors.verticalCenter: parent.verticalCenter
        width: 420
        spacing: 0

        Text {
            id: railClock
            color: root.hi
            font.family: "Nunito"
            font.weight: Font.Bold
            font.pixelSize: 66
            text: Qt.formatTime(new Date(), "hh:mm")
            Timer {
                interval: 1000
                running: true
                repeat: true
                onTriggered: railClock.text = Qt.formatTime(new Date(), "hh:mm")
            }
        }
        Rectangle { width: 108; height: 2; color: root.accent }
        Item { width: 1; height: 14 }
        Text {
            color: root.mut
            font.family: "Nunito"
            font.pixelSize: 15
            text: Qt.formatDate(new Date(), "dddd, d MMMM")
        }
        Item { width: 1; height: 44 }
        Image {
            source: "elto-snail.png"
            sourceSize.width: 64
            sourceSize.height: 64
            fillMode: Image.PreserveAspectFit
            smooth: true
        }
        Item { width: 1; height: 34 }
        Text {
            color: root.hi
            font.family: "Nunito"
            font.weight: Font.DemiBold
            font.pixelSize: 19
            text: {
                const h = new Date().getHours();
                const part = h < 5 ? "Good night"
                           : h < 12 ? "Good morning"
                           : h < 17 ? "Good afternoon"
                           : "Good evening";
                return part + ", " + userBox.currentText;
            }
        }
        Item { width: 1; height: 40 }

        // user picker (kept real: live session has one user; installed systems may have more)
        ComboBox {
            id: userBox
            width: 280
            model: userModel
            currentIndex: userModel.lastIndex
            textRole: "name"
            visible: userModel.count > 1
            palette.text: root.hi
            background: Rectangle {
                color: "transparent"
                border.color: userBox.activeFocus ? root.accent : "#8CA8BAB2"
                border.width: 1
            }
            contentItem: Text {
                text: userBox.currentText
                color: root.hi
                font.family: "Nunito"
                font.pixelSize: 15
                verticalAlignment: Text.AlignVCenter
                leftPadding: 2
            }
        }
        Item { width: 1; height: userBox.visible ? 18 : 0 }

        Text {
            color: root.dim
            font.family: "Nunito"
            font.pixelSize: 14
            text: textConstants.password
        }
        Item { width: 1; height: 6 }
        TextField {
            id: password
            width: 280
            echoMode: TextInput.Password
            placeholderTextColor: root.dim
            color: root.hi
            font.family: "Nunito"
            font.pixelSize: 19
            leftPadding: 0
            rightPadding: 0
            topPadding: 0
            bottomPadding: 8
            focus: true
            background: Item {
                Rectangle {
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.bottom: parent.bottom
                    height: 1
                    color: password.activeFocus ? root.accent : "#8CA8BAB2"
                }
            }
            Keys.onReturnPressed: sddm.login(userBox.currentText, password.text, sessionBox.currentIndex)
            Keys.onEnterPressed: sddm.login(userBox.currentText, password.text, sessionBox.currentIndex)
        }
        Text {
            id: railNotice
            width: 280
            wrapMode: Text.WordWrap
            color: "#E79A8F"
            font.family: "Nunito"
            font.pixelSize: 13
            visible: text.length > 0
        }
        Text {
            color: root.dim
            font.family: "Nunito"
            font.pixelSize: 11
            text: "Enter signs in"
        }
        Item { width: 1; height: 12 }

        // session picker, kept small and quiet
        ComboBox {
            id: sessionBox
            width: 280
            model: sessionModel
            currentIndex: sessionModel.lastIndex
            textRole: "name"
            visible: sessionModel.count > 1
            palette.text: root.hi
            background: Rectangle {
                color: "transparent"
                border.color: "#4D82948C"
                border.width: 1
            }
            contentItem: Text {
                text: sessionBox.currentText
                color: root.mut
                font.family: "Nunito"
                font.pixelSize: 13
                verticalAlignment: Text.AlignVCenter
                leftPadding: 2
            }
        }

        Item { width: 1; height: 46 }
        Row {
            spacing: 30
            Repeater {
                model: [
                    { label: "Sleep", ok: sddm.canSuspend },
                    { label: "Restart", ok: sddm.canReboot },
                    { label: "Shut Down", ok: sddm.canPowerOff }
                ]
                delegate: AbstractButton {
                    id: powerButton
                    required property var modelData
                    required property int index
                    visible: modelData.ok
                    contentItem: Text {
                        text: powerButton.modelData.label
                        color: powerButton.hovered ? root.hi : root.dim
                        font.family: "Nunito"
                        font.pixelSize: 13
                    }
                    background: Item {}
                    onClicked: {
                        if (powerButton.index === 0) sddm.suspend();
                        else if (powerButton.index === 1) sddm.reboot();
                        else sddm.powerOff();
                    }
                }
            }
        }
    }

    // vertical E L T O   O S along the left screen edge
    Text {
        anchors.left: parent.left
        anchors.leftMargin: 20
        anchors.verticalCenter: parent.verticalCenter
        rotation: -90
        color: root.mut
        opacity: 0.8
        font.family: "Nunito"
        font.weight: Font.Bold
        font.letterSpacing: 6
        font.pixelSize: 13
        text: "E L T O   O S"
    }

    Connections {
        target: sddm
        function onLoginFailed() {
            password.text = ""
            railNotice.text = textConstants.loginFailed
        }
        function onLoginSucceeded() {
            railNotice.text = ""
        }
    }
}
