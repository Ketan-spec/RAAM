import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ApplicationWindow {
    visible: true
    width: 1024
    height: 768
    title: "RAAM System"
    color: "#0f172a"

    StackView {
        id: stackView
        anchors.fill: parent
        initialItem: selectionPage
    }

    Component {
        id: selectionPage
        Rectangle {
            color: "#0f172a"
            ColumnLayout {
                anchors.centerIn: parent
                spacing: 20

                Text {
                    text: "RAAM System Selector"
                    color: "white"
                    font.pixelSize: 32
                    font.bold: true
                    Layout.alignment: Qt.AlignHCenter
                }

                RowLayout {
                    spacing: 40
                    Button {
                        text: "Driver Dashboard"
                        font.pixelSize: 20
                        implicitWidth: 250
                        implicitHeight: 80
                        onClicked: stackView.push(driverUIPage)
                        background: Rectangle {
                            color: parent.down ? "#1d4ed8" : "#2563eb"
                            radius: 8
                        }
                        contentItem: Text {
                            text: parent.text
                            color: "white"
                            horizontalAlignment: Text.AlignHCenter
                            verticalAlignment: Text.AlignVCenter
                        }
                    }

                    Button {
                        text: "NHAI Control Center"
                        font.pixelSize: 20
                        implicitWidth: 250
                        implicitHeight: 80
                        onClicked: stackView.push(nhaiUIPage)
                        background: Rectangle {
                            color: parent.down ? "#047857" : "#059669"
                            radius: 8
                        }
                        contentItem: Text {
                            text: parent.text
                            color: "white"
                            horizontalAlignment: Text.AlignHCenter
                            verticalAlignment: Text.AlignVCenter
                        }
                    }
                }
            }
        }
    }

    Component {
        id: driverUIPage
        DriverUI {
            onBackClicked: stackView.pop()
        }
    }

    Component {
        id: nhaiUIPage
        NhaiDashboard {
            onBackClicked: stackView.pop()
        }
    }
}
