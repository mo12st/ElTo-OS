// ElTo "The Painting Listens": media as a washi-taped torn scrap.
// Real MPRIS data and control (same backend as the stock lock MediaControls):
// album art, track, artist, prev/play-pause/next. Transport is drawn as paint
// daubs, not icons. No seek bar (MPRIS position is not exposed here).
import QtQuick
import QtQuick.Controls
import org.kde.plasma.components as PlasmaComponents3
import org.kde.kirigami as Kirigami
import org.kde.plasma.private.mpris as Mpris

Item {
    id: scrap
    signal interacted()
    property bool playing: false
    visible: playerRepeater.count > 0
    implicitWidth: Kirigami.Units.gridUnit * 24
    implicitHeight: Kirigami.Units.gridUnit * 7

    // torn paper card
    Image {
        anchors.fill: parent
        source: "assets/scrap.png"
        fillMode: Image.Stretch
        smooth: true
        rotation: 1.4
    }
    // washi tape
    Rectangle {
        z: 2
        anchors.top: parent.top
        anchors.topMargin: -8
        anchors.horizontalCenter: parent.horizontalCenter
        rotation: -3
        width: 78
        height: 20
        color: "#96BEA0"
        opacity: 0.55
    }

    Repeater {
        id: playerRepeater
        model: Mpris.MultiplexerModel { }

        delegate: Item {
            id: playerRow
            required property int index
            required property var model
            anchors.fill: parent
            anchors.margins: Kirigami.Units.gridUnit
            anchors.topMargin: Kirigami.Units.gridUnit + 4

            Binding {
                target: scrap
                property: "playing"
                value: playerRow.model.playbackStatus === Mpris.PlaybackStatus.Playing
            }

            // album art as a tiny taped print
            Item {
                id: artPrint
                anchors.left: parent.left
                anchors.verticalCenter: parent.verticalCenter
                width: height
                height: parent.height
                Rectangle {
                    anchors.fill: parent
                    anchors.margins: -5
                    color: "#F4F0E0"
                    border.color: "#B8AE98"
                    border.width: 1
                    rotation: -2
                }
                Image {
                    anchors.fill: parent
                    source: playerRow.model.artUrl
                    fillMode: Image.PreserveAspectCrop
                    asynchronous: true
                    smooth: true
                }
            }

            Column {
                id: mediaText
                anchors.left: artPrint.right
                anchors.leftMargin: Kirigami.Units.gridUnit
                anchors.right: transport.left
                anchors.rightMargin: Kirigami.Units.smallSpacing
                anchors.verticalCenter: parent.verticalCenter
                spacing: 2

                PlasmaComponents3.Label {
                    width: parent.width
                    elide: Text.ElideRight
                    maximumLineCount: 1
                    wrapMode: Text.NoWrap
                    textFormat: Text.PlainText
                    color: "#2C4436"
                    font.family: "Nunito"
                    font.italic: true
                    font.pointSize: Kirigami.Theme.defaultFont.pointSize + 2
                    text: playerRow.model.track.length > 0
                          ? playerRow.model.track
                          : (playerRow.model.playbackStatus > Mpris.PlaybackStatus.Stopped
                             ? i18ndc("plasma_shell_org.kde.plasma.desktop", "@info:status", "No title")
                             : i18ndc("plasma_shell_org.kde.plasma.desktop", "@info:status", "No media playing"))
                }
                PlasmaComponents3.Label {
                    width: parent.width
                    elide: Text.ElideRight
                    maximumLineCount: 1
                    wrapMode: Text.NoWrap
                    textFormat: Text.PlainText
                    color: "#8A8271"
                    font.family: "Nunito"
                    font.pointSize: Kirigami.Theme.smallFont.pointSize
                    text: playerRow.model.artist || playerRow.model.identity
                }
            }

            Row {
                id: transport
                anchors.right: parent.right
                anchors.verticalCenter: parent.verticalCenter
                spacing: Kirigami.Units.smallSpacing
                enabled: playerRow.model.canControl

                AbstractButton {
                    id: prevButton
                    width: Kirigami.Units.gridUnit * 2
                    height: width
                    visible: playerRow.model.canGoBack || playerRow.model.canGoNext
                    enabled: playerRow.model.canGoPrevious
                    contentItem: Image {
                        source: "assets/paint/daub-prev.png"
                        fillMode: Image.PreserveAspectFit
                        smooth: true
                        opacity: prevButton.enabled ? (prevButton.hovered ? 1 : 0.85) : 0.3
                    }
                    onClicked: {
                        scrap.interacted()
                        playerRow.model.container.Previous()
                    }
                    Accessible.name: i18ndc("plasma_shell_org.kde.plasma.desktop", "@action:button Accessible only", "Previous track")
                }
                AbstractButton {
                    id: playButton
                    width: Kirigami.Units.gridUnit * 2.4
                    height: width
                    contentItem: Image {
                        source: playerRow.model.playbackStatus === Mpris.PlaybackStatus.Playing
                                ? "assets/paint/daub-pause.png"
                                : "assets/paint/daub-play.png"
                        fillMode: Image.PreserveAspectFit
                        smooth: true
                        opacity: playButton.hovered ? 1 : 0.85
                    }
                    onClicked: {
                        scrap.interacted()
                        playerRow.model.container.PlayPause()
                    }
                    Accessible.name: i18ndc("plasma_shell_org.kde.plasma.desktop", "@action:button Accessible only", "Play or Pause media")
                }
                AbstractButton {
                    id: nextButton
                    width: Kirigami.Units.gridUnit * 2
                    height: width
                    visible: playerRow.model.canGoBack || model.canGoNext
                    enabled: playerRow.model.canGoNext
                    contentItem: Image {
                        source: "assets/paint/daub-next.png"
                        fillMode: Image.PreserveAspectFit
                        smooth: true
                        opacity: nextButton.enabled ? (nextButton.hovered ? 1 : 0.85) : 0.3
                    }
                    onClicked: {
                        scrap.interacted()
                        playerRow.model.container.Next()
                    }
                    Accessible.name: i18ndc("plasma_shell_org.kde.plasma.desktop", "@action:button Accessible only", "Next track")
                }
            }
        }
    }
}
