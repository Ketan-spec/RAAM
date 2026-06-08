import sys
import os

# Set Qt Quick Controls to Basic style to allow custom button backgrounds on macOS
os.environ["QT_QUICK_CONTROLS_STYLE"] = "Basic"

from PyQt6.QtGui import QGuiApplication
from PyQt6.QtQml import QQmlApplicationEngine
from PyQt6.QtCore import Qt
from core.nhai_server import NhaiServer
from core.voice_assistant import VoiceAssistant
from core.http_server import NhaiHttpServer

def main():
    app = QGuiApplication(sys.argv)
    engine = QQmlApplicationEngine()

    # Initialize Application Services
    nhai_server = NhaiServer()
    voice_assistant = VoiceAssistant(nhai_server)
    
    # Initialize and start Network Server (Listening for other laptops)
    network_server = NhaiHttpServer()
    # When Laptop B posts to Laptop A, Laptop A's network server emits this signal.
    # We pipe that signal to the NHAI Server UI logic.
    network_server.new_alert.connect(lambda driver_txt, ai_res: nhai_server.add_update("Network Incident", f"Driver: {driver_txt}\nRAAM: {ai_res}"))
    network_server.start()

    # Expose objects to QML and the QML engine
    engine.rootContext().setContextProperty("nhaiServer", nhai_server)
    engine.rootContext().setContextProperty("voiceAssistant", voice_assistant)

    # Load QML File
    qml_file = os.path.join(os.path.dirname(__file__), "qml", "Main.qml")
    engine.load(qml_file)

    if not engine.rootObjects():
        sys.exit(-1)

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
