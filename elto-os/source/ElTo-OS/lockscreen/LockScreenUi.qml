/*
    ElTo custom lock screen ("P / Aurora rail").
    Visual layer only: the authentication plumbing (PAM authenticator wiring,
    heartbeat, pending-password handling, screen monitor, escape/fade logic)
    follows the stock Plasma lockscreen file this replaces.

    SPDX-License-Identifier: GPL-2.0-or-later
*/

import QtQml
import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import Qt5Compat.GraphicalEffects

import org.kde.plasma.components as PlasmaComponents3
import org.kde.plasma.extras as PlasmaExtras
import org.kde.plasma.private.accessibility
import org.kde.plasma.workspace.components as PW
import org.kde.plasma.workspace.keyboardlayout as Keyboards
import org.kde.plasma.private.keyboardindicator as KeyboardIndicator
import org.kde.kirigami as Kirigami
import org.kde.kscreenlocker as ScreenLocker

import org.kde.plasma.private.sessions
import org.kde.breeze.components

Item {
    id: lockScreenUi

    readonly property bool softwareRendering: GraphicsInfo.api === GraphicsInfo.Software
    property bool expectingPrompt: false
    property bool showPrompt: false

    function handleMessage(msg) {
        if (!msg) {
            return;
        }
        if (!root.notification) {
            root.notification += msg;
        } else if (root.notification.includes(msg)) {
            root.notificationRepeated();
        } else {
            root.notification += "\n" + msg
        }
        lockScreenRoot.uiVisible = true
    }

    property string pendingPassword

    Kirigami.Theme.inherit: false
    Kirigami.Theme.colorSet: Kirigami.Theme.Complementary

    Connections {
        target: authenticator
        function onFailed(kind) {
            if (kind != 0) { // if this is coming from the noninteractive authenticators
                return;
            }
            const msg = i18ndc("plasma_shell_org.kde.plasma.desktop", "@info:status", "Unlocking failed");
            lockScreenUi.handleMessage(msg);
            root.clearPassword();
            authenticator.startAuthenticating();
            notificationRemoveTimer.restart();
        }

        function onSucceeded() {
            // This is important. It stops the all pending authentication processes, preventing timeouts etc.
            authenticator.stopAuthenticating()

            if (!lockScreenUi.expectingPrompt) {
                Qt.quit()
            }
            if (authenticator.hadPrompt) {
                Qt.quit();
            } else {
                mainStack.replace(null, Qt.resolvedUrl("NoPasswordUnlock.qml"),
                    {
                        userListModel: users
                    },
                    StackView.Immediate,
                );
                mainStack.forceActiveFocus();
            }
        }

        function onInfoMessageChanged() {
            lockScreenUi.handleMessage(authenticator.infoMessage);
        }

        function onErrorMessageChanged() {
            lockScreenUi.handleMessage(authenticator.errorMessage);
        }

        function onPromptChanged() {
            lockScreenUi.handleMessage(authenticator.prompt);
        }
        function onPromptForSecretChanged() {
            mainBlock.showPassword = false;
            mainBlock.mainPasswordBox.forceActiveFocus();
            if (lockScreenUi.showPrompt) {
                lockScreenUi.handleMessage(authenticator.promptForSecret);
            }
        }
    }

    SessionManagement {
        id: sessionManagement
    }

    AccessibilityStatus {
        id: accessibilityStatus
    }

    KeyboardIndicator.KeyState {
        id: capsLockState
        key: Qt.Key_CapsLock
    }

    Connections {
        target: sessionManagement
        function onAboutToSuspend() {
            root.clearPassword();
        }
    }

    ListModel {
        id: users

        Component.onCompleted: {
            users.append({
                name: kscreenlocker_userName,
                realName: kscreenlocker_userName,
                icon: kscreenlocker_userImage !== ""
                      ? "file://" + kscreenlocker_userImage.split("/").map(encodeURIComponent).join("/")
                      : "",
            })
        }
    }

    Connections {
        target: authenticator
        function onPamTimeoutChanged(): void {
            if (!authenticator.pamTimeout && lockScreenUi.pendingPassword.length > 0) {
                authenticator.respond(lockScreenUi.pendingPassword);
                lockScreenUi.pendingPassword = "";
                mainBlock.enabled = true;
            }
        }
    }

    MouseArea {
        id: lockScreenRoot

        property bool uiVisible: false
        property bool seenPositionChange: false
        property bool blockUI: containsMouse && (mainStack.depth > 1 || mainBlock.mainPasswordBox.text.length > 0 || Keyboards.KWinVirtualKeyboard.visible)

        x: parent.x
        y: parent.y
        width: parent.width
        height: parent.height
        hoverEnabled: true
        cursorShape: uiVisible ? Qt.ArrowCursor : Qt.BlankCursor
        drag.filterChildren: true
        onPressed: uiVisible = true;
        onPositionChanged: {
            uiVisible = seenPositionChange;
            seenPositionChange = true;
        }
        onUiVisibleChanged: {
            if (uiVisible) {
                Window.window.requestActivate();
            }

            if (blockUI) {
                fadeoutTimer.running = false;
            } else if (uiVisible) {
                fadeoutTimer.restart();
            }
            authenticator.startAuthenticating();
        }

        Timer { // heart beat keeping the backend active for as long as we are in visible state
            interval: 1000
            running: !authenticator.unlocked && parent.uiVisible
            repeat: true
            onTriggered: authenticator.startAuthenticating()
        }

        onBlockUIChanged: {
            if (blockUI) {
                fadeoutTimer.running = false;
                uiVisible = true;
            } else {
                fadeoutTimer.restart();
            }
        }
        ScreenLocker.ActiveScreenMonitor {
            id: activeScreenMonitor
            lockscreenState: ScreenLocker.LockscreenState
            window: lockScreenRoot.Window.window
            onActiveChanged: {
                if(!active) {
                    lockScreenRoot.uiVisible = false;
                }
            }
        }
        Keys.onEscapePressed: {
            // If the escape key is pressed, kscreenlocker will turn off the screen.
            // We do not want to show the password prompt in this case.
            if (uiVisible) {
                uiVisible = false;
                if (Keyboards.KWinVirtualKeyboard.visible) {
                    Keyboards.KWinVirtualKeyboard.active = false;
                }
                root.clearPassword();
            }
        }
        Keys.onPressed: event => {
            uiVisible = true;
            event.accepted = false;
        }
        Timer {
            id: fadeoutTimer
            interval: 10000
            onTriggered: {
                if (!lockScreenRoot.blockUI) {
                    mainBlock.mainPasswordBox.showPassword = false;
                    lockScreenRoot.uiVisible = false;
                }
            }
        }
        Timer {
            id: notificationRemoveTimer
            interval: 3000
            onTriggered: root.notification = ""
        }

        PropertyAnimation {
            id: launchAnimation
            target: lockScreenRoot
            property: "opacity"
            from: 0
            to: 1
            duration: Kirigami.Units.veryLongDuration * 2
        }

        Component.onCompleted: launchAnimation.start();

        // ---- ElTo background: aurora art + left scrim for the rail ----
        Item {
            id: lockBg
            anchors.fill: parent
            opacity: lockScreenRoot.uiVisible ? 1 : 0.62
            Behavior on opacity {
                OpacityAnimator {
                    duration: Kirigami.Units.veryLongDuration * 2
                    easing.type: Easing.InOutQuad
                }
            }

            Image {
                anchors.fill: parent
                source: "assets/elto-lock-aurora.png"
                fillMode: Image.PreserveAspectCrop
                smooth: true
            }
            Rectangle {
                anchors.left: parent.left
                anchors.top: parent.top
                anchors.bottom: parent.bottom
                width: parent.width * 0.46
                gradient: Gradient {
                    orientation: Gradient.Horizontal
                    GradientStop { position: 0.0; color: Qt.rgba(13/255, 22/255, 20/255, 0.47) }
                    GradientStop { position: 0.6; color: Qt.rgba(13/255, 22/255, 20/255, 0.22) }
                    GradientStop { position: 1.0; color: "transparent" }
                }
            }
        }

        // Idle state: aurora plus one large centered clock, like stock.
        Clock {
            id: clock
            property Item shadow: clockShadow
            anchors.centerIn: parent
            opacity: lockScreenRoot.uiVisible ? 0 : 1
            visible: opacity > 0
            Behavior on opacity {
                OpacityAnimator {
                    duration: Kirigami.Units.veryLongDuration * 2
                    easing.type: Easing.InOutQuad
                }
            }
        }
        DropShadow {
            id: clockShadow
            anchors.fill: clock
            source: clock
            visible: !lockScreenUi.softwareRendering && clock.visible
            radius: 7
            verticalOffset: 0.8
            samples: 15
            spread: 0.2
            color : Qt.rgba(0, 0, 0, 0.7)
        }

        StackView {
            id: mainStack
            anchors.fill: parent
            focus: true //StackView is an implicit focus scope, so we need to give this focus so the item inside will have it

            // this isn't implicit, otherwise items still get processed for the scenegraph
            visible: opacity > 0
            opacity: lockScreenRoot.uiVisible ? 1 : 0
            Behavior on opacity {
                OpacityAnimator {
                    duration: Kirigami.Units.longDuration
                    easing.type: Easing.InOutQuad
                }
            }

            initialItem: Item {
                id: mainBlock

                property bool lockScreenUiVisible: lockScreenRoot.uiVisible
                property alias mainPasswordBox: passwordBox
                property alias showPassword: passwordBox.showPassword
                signal passwordResult(string password)

                function startLogin() {
                    const password = passwordBox.text
                    // Focus shift first: works around QTBUG-55460.
                    mainStack.forceActiveFocus();
                    passwordResult(password);
                }

                StackView.onStatusChanged: {
                    // prepare for presenting again to the user
                    if (StackView.status === StackView.Activating) {
                        mainPasswordBox.clear();
                        mainPasswordBox.focus = true;
                        root.notification = "";
                    }
                }

                onPasswordResult: password => {
                    if (authenticator.pamTimeout) {
                        lockScreenUi.pendingPassword = password
                        mainBlock.enabled = false
                    } else {
                        authenticator.respond(password)
                    }
                }

                // ---- The rail ----
                Column {
                    id: rail
                    anchors.left: parent.left
                    anchors.leftMargin: Kirigami.Units.gridUnit * 4
                    anchors.verticalCenter: parent.verticalCenter
                    width: Kirigami.Units.gridUnit * 22
                    spacing: 0

                    Text {
                        id: railClock
                        color: "#f0f6f2"
                        font.family: "Nunito"
                        font.weight: Font.Bold
                        font.pixelSize: Kirigami.Units.gridUnit * 3.6
                        text: Qt.formatTime(new Date(), "hh:mm")
                        Timer {
                            interval: 1000
                            running: true
                            repeat: true
                            onTriggered: railClock.text = Qt.formatTime(new Date(), "hh:mm")
                        }
                    }
                    Rectangle {
                        id: railRule
                        width: Kirigami.Units.gridUnit * 6
                        height: 2
                        color: "#2bad9e"
                    }
                    Item { width: 1; height: Kirigami.Units.gridUnit * 0.8 }
                    Text {
                        id: railDate
                        color: "#a8bab2"
                        font.family: "Nunito"
                        font.pixelSize: Kirigami.Units.gridUnit * 0.85
                        text: Qt.formatDate(new Date(), "dddd, d MMMM")
                    }
                    Item { width: 1; height: Kirigami.Units.gridUnit * 2.6 }
                    Image {
                        source: "assets/elto-lock-snail.png"
                        width: Kirigami.Units.gridUnit * 3.6
                        fillMode: Image.PreserveAspectFit
                        smooth: true
                    }
                    Item { width: 1; height: Kirigami.Units.gridUnit * 2.0 }
                    Text {
                        id: railGreeting
                        color: "#f0f6f2"
                        font.family: "Nunito"
                        font.weight: Font.DemiBold
                        font.pixelSize: Kirigami.Units.gridUnit * 1.05
                        text: {
                            const h = new Date().getHours();
                            const part = h < 5 ? i18nd("plasma_shell_org.kde.plasma.desktop", "Good night")
                                       : h < 12 ? i18nd("plasma_shell_org.kde.plasma.desktop", "Good morning")
                                       : h < 17 ? i18nd("plasma_shell_org.kde.plasma.desktop", "Good afternoon")
                                       : i18nd("plasma_shell_org.kde.plasma.desktop", "Good evening");
                            return part + ", " + kscreenlocker_userName;
                        }
                    }
                    Item { width: 1; height: Kirigami.Units.gridUnit * 2.6 }
                    Text {
                        color: "#82948c"
                        font.family: "Nunito"
                        font.pixelSize: Kirigami.Units.gridUnit * 0.8
                        text: i18ndc("plasma_shell_org.kde.plasma.desktop", "@info:placeholder in text field", "Password")
                    }
                    Item { width: 1; height: 6 }

                    PlasmaExtras.PasswordField {
                        id: passwordBox
                        width: Kirigami.Units.gridUnit * 15
                        font.family: "Nunito"
                        font.pixelSize: Kirigami.Units.gridUnit * 1.05
                        color: "#f0f6f2"
                        placeholderTextColor: "#82948c"
                        text: PasswordSync.password
                        focus: true
                        cursorVisible: visible
                        leftPadding: 0
                        rightPadding: 0
                        topPadding: 0
                        bottomPadding: 8
                        echoMode: TextInput.Password

                        background: Item {
                            Rectangle {
                                anchors.left: parent.left
                                anchors.right: parent.right
                                anchors.bottom: parent.bottom
                                height: 1
                                color: passwordBox.activeFocus ? "#2bad9e" : Qt.rgba(168/255, 186/255, 178/255, 0.55)
                                Behavior on color { ColorAnimation { duration: 150 } }
                            }
                        }

                        onAccepted: {
                            if (mainBlock.lockScreenUiVisible) {
                                mainBlock.startLogin();
                            }
                        }

                        Connections {
                            target: root
                            function onClearPassword() {
                                passwordBox.forceActiveFocus()
                                passwordBox.text = "";
                                passwordBox.text = Qt.binding(() => PasswordSync.password);
                            }
                        }
                    }

                    Text {
                        id: railNotice
                        width: Kirigami.Units.gridUnit * 15
                        wrapMode: Text.WordWrap
                        color: Kirigami.Theme.negativeTextColor
                        font.family: "Nunito"
                        font.pixelSize: Kirigami.Units.gridUnit * 0.75
                        text: {
                            const parts = [];
                            if (capsLockState.locked) {
                                parts.push(i18ndc("plasma_shell_org.kde.plasma.desktop", "@info:status", "Caps Lock is on"));
                            }
                            if (accessibilityStatus.slowKeysEnabled) {
                                parts.push(i18ndc("plasma_shell_org.kde.plasma.desktop", "@info:status", "Slow Keys are enabled"));
                            }
                            if (root.notification) {
                                parts.push(root.notification);
                            }
                            return parts.join(" • ");
                        }
                        visible: text.length > 0
                    }
                    Text {
                        id: railHint
                        color: "#82948c"
                        font.family: "Nunito"
                        font.pixelSize: Kirigami.Units.gridUnit * 0.62
                        text: i18nd("plasma_shell_org.kde.plasma.desktop", "Enter unlocks")
                    }

                    Item { width: 1; height: Kirigami.Units.gridUnit * 3.2 }

                    Row {
                        spacing: Kirigami.Units.gridUnit * 1.6
                        Repeater {
                            model: [
                                { label: i18nd("plasma_shell_org.kde.plasma.desktop", "Sleep"),
                                  ok: sessionManagement.canSuspend,
                                  act: () => sessionManagement.suspend() },
                                { label: i18nd("plasma_shell_org.kde.plasma.desktop", "Restart"),
                                  ok: sessionManagement.canReboot,
                                  act: () => sessionManagement.requestReboot() },
                                { label: i18nd("plasma_shell_org.kde.plasma.desktop", "Shut Down"),
                                  ok: sessionManagement.canShutdown,
                                  act: () => sessionManagement.requestShutdown() },
                            ]
                            delegate: QQC2.AbstractButton {
                                id: powerButton
                                required property var modelData
                                visible: modelData.ok
                                contentItem: Text {
                                    text: powerButton.modelData.label
                                    color: powerButton.hovered ? "#f0f6f2" : "#82948c"
                                    font.family: "Nunito"
                                    font.pixelSize: Kirigami.Units.gridUnit * 0.75
                                    Behavior on color { ColorAnimation { duration: 120 } }
                                }
                                background: Item {}
                                onClicked: powerButton.modelData.act()
                            }
                        }
                    }
                }

                // vertical E L T O   O S along the left screen edge
                Text {
                    anchors.left: parent.left
                    anchors.leftMargin: Kirigami.Units.gridUnit * 1.1
                    anchors.verticalCenter: parent.verticalCenter
                    rotation: -90
                    color: "#a8bab2"
                    opacity: 0.8
                    font.family: "Nunito"
                    font.weight: Font.Bold
                    font.letterSpacing: Kirigami.Units.gridUnit * 0.35
                    font.pixelSize: Kirigami.Units.gridUnit * 0.75
                    text: "E L T O   O S"
                }
            }
        }

        Loader {
            z: 2
            active: root.viewVisible
            source: "LockOsd.qml"
            anchors {
                horizontalCenter: parent.horizontalCenter
                bottom: parent.bottom
                bottomMargin: Kirigami.Units.gridUnit
            }
        }

        // Note: Containment masks stretch clickable area of their buttons to
        // the screen edges, essentially making them adhere to Fitts's law.
        RowLayout {
            id: footer
            anchors {
                bottom: parent.bottom
                left: parent.left
                right: parent.right
                margins: Kirigami.Units.smallSpacing
            }
            spacing: Kirigami.Units.smallSpacing

            PlasmaComponents3.ToolButton {
                id: virtualKeyboardButton

                focusPolicy: Qt.TabFocus
                text: i18ndc("plasma_shell_org.kde.plasma.desktop", "Button to show/hide virtual keyboard", "Virtual Keyboard")
                icon.name: Keyboards.KWinVirtualKeyboard.visible ? "input-keyboard-virtual-on" : "input-keyboard-virtual-off"
                onClicked: {
                    if (Keyboards.KWinVirtualKeyboard.visible) {
                        Keyboards.KWinVirtualKeyboard.active = false;
                    } else {
                        // Otherwise the password field loses focus and on-screen keyboard
                        // keystrokes get eaten
                        mainBlock.mainPasswordBox.forceActiveFocus();
                        Keyboards.KWinVirtualKeyboard.forceActivate();
                    }
                }

                Layout.fillHeight: true
                containmentMask: Item {
                    parent: virtualKeyboardButton
                    anchors.fill: parent
                    anchors.leftMargin: -footer.anchors.margins
                    anchors.bottomMargin: -footer.anchors.margins
                }
            }

            PlasmaComponents3.ToolButton {
                id: keyboardButton

                focusPolicy: Qt.TabFocus
                Accessible.description: i18ndc("plasma_shell_org.kde.plasma.desktop", "Button to change keyboard layout", "Switch layout")
                icon.name: "input-keyboard"

                PW.KeyboardLayoutSwitcher {
                    id: keyboardLayoutSwitcher

                    anchors.fill: parent
                    acceptedButtons: Qt.NoButton
                }

                text: keyboardLayoutSwitcher.layoutNames.longName
                onClicked: keyboardLayoutSwitcher.keyboardLayout.switchToNextLayout()

                visible: keyboardLayoutSwitcher.hasMultipleKeyboardLayouts

                Layout.fillHeight: true
                containmentMask: Item {
                    parent: keyboardButton
                    anchors.fill: parent
                    anchors.leftMargin: virtualKeyboardButton.visible ? 0 : -footer.anchors.margins
                    anchors.bottomMargin: -footer.anchors.margins
                }
            }

            Item {
                Layout.fillWidth: true
            }

            Battery {}
        }
    }
}
