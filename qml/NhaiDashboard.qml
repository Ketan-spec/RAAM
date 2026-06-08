import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: root
    color: "#0f172a"
    signal backClicked()

    Connections {
        target: nhaiServer
        function onAlerts_updated(alertsList) {
            alertsModel.clear()
            for (var i = 0; i < alertsList.length; i++) {
                alertsModel.append(alertsList[i])
            }
        }
    }

    Component.onCompleted: {
        var alerts = nhaiServer.getAlerts()
        for (var i = 0; i < alerts.length; i++) {
            alertsModel.append(alerts[i])
        }
    }

    ListModel {
        id: alertsModel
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
                text: "NHAI Control Center"
                color: "white"
                font.pixelSize: 24
                font.bold: true
            }
            Item { Layout.fillWidth: true }
            Rectangle {
                width: 12
                height: 12
                radius: 6
                color: "#10b981"
                SequentialAnimation on opacity {
                    loops: Animation.Infinite
                    NumberAnimation { to: 0.3; duration: 800 }
                    NumberAnimation { to: 1.0; duration: 800 }
                }
            }
            Text {
                text: "SYSTEM ONLINE"
                color: "#10b981"
                font.pixelSize: 14
            }
        }

        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 20

            // ESP Hardware Terminal UI
            Rectangle {
                Layout.fillWidth: true
                Layout.fillHeight: true
                Layout.preferredWidth: 600
                color: "#1e293b"
                radius: 12
                border.color: "#334155"

                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 15
                    
                    RowLayout {
                        Text {
                            text: "Hardware Serial Monitor"
                            color: "white"
                            font.pixelSize: 18
                            font.bold: true
                        }
                        Item { Layout.fillWidth: true }
                        Text {
                            id: serialStatusTxt
                            text: "Connecting..."
                            color: "#94a3b8"
                        }
                    }
                    
                    Rectangle { height: 1; Layout.fillWidth: true; color: "#334155" }

                    Rectangle {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        color: "#0f172a"
                        radius: 8
                        clip: true
                        
                        Flickable {
                            id: flickable
                            anchors.fill: parent
                            anchors.margins: 10
                            contentHeight: serialTextItem.height
                            clip: true
                            
                            Text {
                                id: serialTextItem
                                width: parent.width
                                color: "#34d399"
                                font.family: "Menlo"
                                font.pixelSize: 14
                                text: ""
                                wrapMode: Text.WrapAnywhere
                            }
                            
                            onContentHeightChanged: {
                                flickable.contentY = Math.max(0, flickable.contentHeight - flickable.height)
                            }
                        }
                    }
                    
                    RowLayout {
                        Layout.fillWidth: true
                        TextField {
                            id: serialInput
                            Layout.fillWidth: true
                            placeholderText: "Type payload to send to ESP8266..."
                            color: "white"
                            background: Rectangle { color: "#334155"; radius: 6 }
                            onAccepted: sendBtn.clicked()
                        }
                        Button {
                            id: sendBtn
                            text: "Send"
                            onClicked: {
                                if (serialInput.text !== "") {
                                    nhaiServer.sendSerialMessage(serialInput.text)
                                    serialInput.text = ""
                                }
                            }
                        }
                    }
                }
                
                Connections {
                    target: nhaiServer
                    function onSerial_updated(msg) {
                        serialTextItem.text += msg + "\n"
                    }
                    function onSerial_status(status) {
                        serialStatusTxt.text = status
                    }
                }
            }

            // Alerts Feed
            Rectangle {
                Layout.fillHeight: true
                Layout.preferredWidth: 400
                color: "#1e293b"
                radius: 12
                border.color: "#334155"
                
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 15
                    
                    Text {
                        text: "Incoming Alerts"
                        color: "white"
                        font.pixelSize: 18
                        font.bold: true
                    }
                    
                    Rectangle { height: 1; Layout.fillWidth: true; color: "#334155" }

                    ListView {
                        id: alertsList
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        clip: true
                        model: alertsModel
                        spacing: 10
                        
                        delegate: Rectangle {
                            width: ListView.view.width
                            height: 80
                            color: "#0f172a"
                            radius: 8
                            border.color: "#ef4444"
                            border.width: 1
                            
                            RowLayout {
                                anchors.fill: parent
                                anchors.margins: 10
                                ColumnLayout {
                                    Layout.fillWidth: true
                                    Text {
                                        text: title
                                        color: "#ef4444"
                                        font.bold: true
                                        font.pixelSize: 14
                                    }
                                    Text {
                                        text: message
                                        color: "#94a3b8"
                                        font.pixelSize: 12
                                        Layout.fillWidth: true
                                        wrapMode: Text.WordWrap
                                    }
                                }
                                Text {
                                    text: timestamp
                                    color: "#64748b"
                                    font.pixelSize: 12
                                    Layout.alignment: Qt.AlignTop
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
