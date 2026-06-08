import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: root
    color: "#0f172a"
    signal backClicked()

    Connections {
        target: voiceAssistant
        function onTranscript_updated(sender, message) {
            chatModel.append({"senderName": sender, "messageText": message})
        }
        function onAi_status_changed(status) {
            statusText.text = "AI Status: " + status
            if (status === "Listening...") {
                pulseAnim.start()
                micRect.color = "#ef4444"
            } else {
                pulseAnim.stop()
                micRect.scale = 1.0
                micRect.color = "#3b82f6"
            }
        }
    }

    ListModel {
        id: chatModel
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 20
        spacing: 20

        RowLayout {
            Button {
                text: "← Back"
                onClicked: root.backClicked()
            }
            Item { Layout.fillWidth: true }
            Text {
                text: "Vehicle Telemetry"
                color: "#94a3b8"
                font.pixelSize: 18
            }
        }

        RowLayout {
            spacing: 20
            Layout.fillWidth: true
            
            // Dashboard Widgets
            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 120
                color: "#1e293b"
                radius: 12
                ColumnLayout {
                    anchors.centerIn: parent
                    Text { text: "SPEED"; color: "#94a3b8"; font.pixelSize: 14; Layout.alignment: Qt.AlignHCenter }
                    Text { text: "0 km/h"; color: "#ef4444"; font.pixelSize: 32; font.bold: true; Layout.alignment: Qt.AlignHCenter }
                }
            }
            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 120
                color: "#1e293b"
                radius: 12
                ColumnLayout {
                    anchors.centerIn: parent
                    Text { text: "ENGINE"; color: "#94a3b8"; font.pixelSize: 14; Layout.alignment: Qt.AlignHCenter }
                    Text { text: "P0300 Misfire"; color: "#f59e0b"; font.pixelSize: 24; font.bold: true; Layout.alignment: Qt.AlignHCenter }
                }
            }
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.fillHeight: true
            color: "#1e293b"
            radius: 12
            border.color: "#334155"
            
            ListView {
                anchors.fill: parent
                anchors.margins: 10
                model: chatModel
                clip: true
                delegate: Column {
                    width: ListView.view.width
                    padding: 5
                    spacing: 2
                    Text {
                        text: senderName
                        color: senderName === "Driver" ? "#60a5fa" : "#34d399"
                        font.bold: true
                        font.pixelSize: 14
                    }
                    Text {
                        text: messageText
                        color: "white"
                        font.pixelSize: 16
                        width: parent.width
                        wrapMode: Text.WordWrap
                    }
                }
            }
        }

        RowLayout {
            Layout.alignment: Qt.AlignHCenter
            spacing: 30

            ColumnLayout {
                spacing: 10
                Rectangle {
                    id: micRect
                    width: 80
                    height: 80
                    radius: 40
                    color: "#3b82f6"
                    Layout.alignment: Qt.AlignHCenter

                    Text {
                        anchors.centerIn: parent
                        text: "MIC"
                        color: "white"
                        font.bold: true
                    }

                    SequentialAnimation {
                        id: pulseAnim
                        loops: Animation.Infinite
                        NumberAnimation { target: micRect; property: "scale"; to: 1.2; duration: 500; easing.type: Easing.InOutQuad }
                        NumberAnimation { target: micRect; property: "scale"; to: 1.0; duration: 500; easing.type: Easing.InOutQuad }
                    }

                    MouseArea {
                        anchors.fill: parent
                        onClicked: voiceAssistant.startListening()
                    }
                }
                Text {
                    id: statusText
                    text: "AI Status: Idle"
                    color: "#94a3b8"
                    Layout.alignment: Qt.AlignHCenter
                }
            }

            Rectangle {
                width: 80
                height: 80
                radius: 40
                color: "#ef4444"
                Text {
                    anchors.centerIn: parent
                    text: "SOS"
                    color: "white"
                    font.bold: true
                }
                MouseArea {
                    anchors.fill: parent
                    onClicked: nhaiServer.triggerSos()
                }
            }
        }
    }
}
