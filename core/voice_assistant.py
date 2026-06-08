import pyttsx3
import speech_recognition as sr
from PyQt6.QtCore import QObject, pyqtSlot, pyqtSignal, QThread
from core.ai_client import AIClient

class VoiceWorker(QThread):
    transcription_ready = pyqtSignal(str)
    speech_started = pyqtSignal()
    speech_finished = pyqtSignal()
    error_occurred = pyqtSignal(str)

    def __init__(self, mode="listen", text_to_speak=""):
        super().__init__()
        self.mode = mode
        self.text_to_speak = text_to_speak
        self.recognizer = sr.Recognizer()

    def run(self):
        if self.mode == "listen":
            try:
                with sr.Microphone() as source:
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    self.speech_started.emit()
                    audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                    self.speech_finished.emit()
                    text = self.recognizer.recognize_google(audio)
                    self.transcription_ready.emit(text)
            except sr.WaitTimeoutError:
                self.error_occurred.emit("Timeout listening to audio.")
            except sr.UnknownValueError:
                self.error_occurred.emit("Could not understand audio.")
            except Exception as e:
                self.error_occurred.emit(str(e))
        elif self.mode == "speak":
            try:
                engine = pyttsx3.init()
                engine.setProperty('rate', 160)
                engine.say(self.text_to_speak)
                engine.runAndWait()
            except Exception as e:
                self.error_occurred.emit(str(e))

import requests
from core.config import SERVER_IP, SERVER_PORT

class VoiceAssistant(QObject):
    transcript_updated = pyqtSignal(str, str) # sender, message
    ai_status_changed = pyqtSignal(str)

    def __init__(self, nhai_server=None):
        super().__init__()
        self.nhai_server = nhai_server
        self.history = []

    @pyqtSlot()
    def startListening(self):
        self.ai_status_changed.emit("Listening...")
        self.worker = VoiceWorker(mode="listen")
        self.worker.transcription_ready.connect(self.on_transcription)
        self.worker.error_occurred.connect(self.on_error)
        self.worker.start()

    def on_transcription(self, text):
        self.ai_status_changed.emit("Sending to Laptop A...")
        self.transcript_updated.emit("Driver", text)
        self.history.append({"role": "driver", "content": text})
        
        # Send to Server Node (Laptop A)
        try:
            url = f"http://{SERVER_IP}:{SERVER_PORT}/api/emergency"
            res = requests.post(url, json={"text": text}, timeout=15)
            if res.status_code == 200:
                response = res.json().get("response", "Error getting valid response.")
            else:
                response = f"Server returned error code: {res.status_code}"
        except Exception as e:
            response = "Could not reach NHAI server over the ESP Wi-Fi network."
            
        self.transcript_updated.emit("RAAM", response)
        self.history.append({"role": "RAAM", "content": response})
        self.ai_status_changed.emit("Idle")
        
        self.speak(response)
        
        # Keep local UI alert for visual feedback (optional)
        if self.nhai_server:
            self.nhai_server.add_update("Local Driver Device", "Sent Voice Packet Over ESP Network")

    def speak(self, text):
        self.speaker = VoiceWorker(mode="speak", text_to_speak=text)
        self.speaker.start()

    def on_error(self, err):
        self.ai_status_changed.emit("Idle")
        print("Voice Error:", err)
