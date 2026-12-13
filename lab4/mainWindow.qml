
import QtQuick 2.0
import QtQuick.Window 2.3

import "."

Window {
    id: root
    visible: true
    width: 1000
    height: 720
    title: "Paint!"

    onClosing: _backend.save_if_changed()

    Connections {
        target: _backend
        function onSnapshotRequested() {
            _backend.save_canvas(canvas.toDataURL("image/png"))
        }
        function onStatusChanged(message) {
            status.text = message
        }
    }

    Rectangle {
        id: tools
        width: parent.width
        height: 150
        color: "#545454"

        property color paintColor: "#33B5E5"
        property int thickness: 1
        property int spacing: 4

        Column {
            spacing: tools.spacing
            anchors.centerIn: parent

            Row {
                spacing: tools.spacing
                anchors.horizontalCenter: parent.horizontalCenter

                Repeater {
                    model: ["#33B5E5", "#99CC00", "#FFBB33", "#FF4444"]
                    Square {
                        active: tools.paintColor === color
                        color: modelData
                        onClicked: tools.paintColor = color
                    }
                }
            }

            Row {
                spacing: tools.spacing
                anchors.horizontalCenter: parent.horizontalCenter

                Repeater {
                    model: [1,2,3,4,5]

                    Circle {
                        id: circle
                        active: tools.thickness === thickness
                        thickness: modelData
                        text: thickness
                        onClicked: tools.thickness = thickness
                    }
                }
            }
        }

    }

    Canvas {
        id: canvas
        anchors {
            left: parent.left
            right: parent.right
            top: tools.bottom
            bottom: status.top
            margins: 8
        }

        property real lastX
        property real lastY
        property color color: tools.paintColor
        property bool pendingStroke: false

        onPaint: {
            var ctx = getContext("2d")
            ctx.globalCompositeOperation = "destination-over"
            ctx.fillStyle = "white"
            ctx.fillRect(0, 0, width, height)
            ctx.globalCompositeOperation = "source-over"
            if (!pendingStroke)
                return
            pendingStroke = false
            ctx.lineWidth = tools.thickness
            ctx.lineCap = "round"
            ctx.strokeStyle = canvas.color
            ctx.beginPath()
            ctx.moveTo(lastX, lastY)

            lastX = paint_area.mouseX
            lastY = paint_area.mouseY

            ctx.lineTo(lastX, lastY)
            ctx.stroke()
            _backend.canvas_changed()
        }

        MouseArea {
            id: paint_area
            anchors.fill: parent

            onPressed: {
                canvas.lastX = mouseX
                canvas.lastY = mouseY
            }

            onPositionChanged: {
                canvas.pendingStroke = true
                canvas.requestPaint()
            }
        }
    }

    Text {
        id: status
        anchors.bottom: parent.bottom
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottomMargin: 6
        color: "#545454"
        text: "Автосохранение каждые 5 секунд · autosave.png"
    }
}
