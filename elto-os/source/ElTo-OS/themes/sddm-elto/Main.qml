// ElTo SDDM theme "The Unfinished Painting" (approved on his own watercolor
// plate, 14304840: painting lock design becomes the SDDM sign-in too).
// His painting stays untouched; everything live sits on top: paint-digit clock,
// torn-scrap password, real SDDM authentication, real session/power actions.
import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import SddmComponents 2.0 as Sddm

Rectangle {
    id: root
    width: 1920
    height: 1080
    color: "#F6F1E4"

    property string ink: "#2C4436"
    property string mut: "#6E7F70"
    property string dim: "#9AA693"
    property string accent: "#3E7C6B"

    Image {
        anchors.fill: parent
        source: "assets/painting.png"
        fillMode: Image.PreserveAspectCrop
        smooth: true
    }

    // ---- date + paint clock, upper-left calm area ----
    Text {
        id: dateLabel
        anchors.left: parent.left
        anchors.leftMargin: parent.width * 0.068
        anchors.top: parent.top
        anchors.topMargin: parent.height * 0.078
        color: root.mut
        font.family: "Nunito"
        font.weight: Font.DemiBold
        font.pixelSize: 17
        font.letterSpacing: 4
        text: Qt.formatDate(new Date(), "dddd, d MMMM").toUpperCase()
    }
    Row {
        id: paintClock
        anchors.left: parent.left
        anchors.leftMargin: parent.width * 0.062
        anchors.top: dateLabel.bottom
        anchors.topMargin: 10
        spacing: 2

        property string timeString: Qt.formatTime(new Date(), "hh:mm")
        Timer {
            interval: 1000
            running: true
            repeat: true
            onTriggered: paintClock.timeString = Qt.formatTime(new Date(), "hh:mm")
        }
        Repeater {
            model: paintClock.timeString.length
            delegate: Image {
                required property int index
                property string ch: paintClock.timeString.charAt(index)
                source: "assets/paint/paint-" + (ch === ":" ? "colon" : "d" + ch) + ".png"
                width: ch === ":" ? 52 : 92
                height: 152
                fillMode: Image.PreserveAspectFit
                smooth: true
            }
        }
    }

    // ---- sign-in, lower-left calm area: greeting above a torn scrap ----
    Column {
        anchors.left: parent.left
        anchors.leftMargin: parent.width * 0.068
        anchors.top: parent.top
        anchors.topMargin: parent.height * 0.60
        spacing: 0

        Text {
            color: root.ink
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
        Item { width: 1; height: 14 }

        // torn paper scrap with the real password field on top
        Item {
            width: 470
            height: 168

            Image {
                anchors.fill: parent
                source: "assets/scrap.png"
                fillMode: Image.Stretch
                smooth: true
                rotation: -1.6
            }
            Column {
                anchors.fill: parent
                anchors.leftMargin: 34
                anchors.rightMargin: 30
                anchors.topMargin: 22
                rotation: -1.6
                spacing: 6

                Text {
                    color: "#8A8271"
                    font.family: "Nunito"
                    font.italic: true
                    font.pixelSize: 14
                    text: textConstants.password
                }
                TextField {
                    id: password
                    width: parent.width
                    echoMode: TextInput.Password
                    color: root.ink
                    placeholderTextColor: "#8A8271"
                    font.family: "Nunito"
                    font.pixelSize: 20
                    leftPadding: 2
                    rightPadding: 2
                    topPadding: 0
                    bottomPadding: 0
                    focus: true
                    background: Item {}
                    Keys.onReturnPressed: sddm.login(userBox.currentText, password.text, sessionBox.currentIndex)
                    Keys.onEnterPressed: sddm.login(userBox.currentText, password.text, sessionBox.currentIndex)
                }
                Text {
                    color: "#9A9280"
                    font.family: "Nunito"
                    font.pixelSize: 12
                    text: "Enter signs in"
                }
            }
        }
        Item { width: 1; height: 10 }
        Text {
            id: notice
            width: 470
            wrapMode: Text.WordWrap
            color: "#B0603C"
            font.family: "Nunito"
            font.pixelSize: 13
            visible: text.length > 0
        }
        Item { width: 1; height: 12 }

        // user picker (real; live session has one user)
        ComboBox {
            id: userBox
            width: 280
            model: userModel
            currentIndex: userModel.lastIndex
            textRole: "name"
            visible: userModel.count > 1
            palette.text: root.ink
            background: Rectangle {
                color: "transparent"
                border.color: userBox.activeFocus ? root.accent : "#809AA693"
                border.width: 1
            }
            contentItem: Text {
                text: userBox.currentText
                color: root.ink
                font.family: "Nunito"
                font.pixelSize: 15
                verticalAlignment: Text.AlignVCenter
                leftPadding: 2
            }
        }
        Item { width: 1; height: userBox.visible ? 12 : 0 }
        // session picker, small and quiet
        ComboBox {
            id: sessionBox
            width: 280
            model: sessionModel
            currentIndex: sessionModel.lastIndex
            textRole: "name"
            visible: sessionModel.count > 1
            palette.text: root.ink
            background: Rectangle {
                color: "transparent"
                border.color: "#609AA693"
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
    }

    // ---- wordmark, top center, quiet ----
    Text {
        anchors.top: parent.top
        anchors.topMargin: parent.height * 0.032
        anchors.horizontalCenter: parent.horizontalCenter
        color: "#8FA092"
        font.family: "Nunito"
        font.weight: Font.DemiBold
        font.pixelSize: 19
        text: "ElTo OS"
    }

    // ---- signature, bottom center ----
    Text {
        anchors.bottom: parent.bottom
        anchors.bottomMargin: parent.height * 0.055
        anchors.horizontalCenter: parent.horizontalCenter
        rotation: -2
        color: "#788A78"
        font.family: "Nunito"
        font.italic: true
        font.pixelSize: 21
        text: "Not lost. Just exploring."
    }

    // ---- power actions, bottom-left, quiet text ----
    Row {
        anchors.left: parent.left
        anchors.leftMargin: parent.width * 0.068
        anchors.bottom: parent.bottom
        anchors.bottomMargin: parent.height * 0.045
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
                    color: powerButton.hovered ? root.ink : root.mut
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

    Connections {
        target: sddm
        function onLoginFailed() {
            password.text = ""
            notice.text = textConstants.loginFailed
        }
        function onLoginSucceeded() {
            notice.text = ""
        }
    }
}
