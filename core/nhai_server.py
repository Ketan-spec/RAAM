import datetime
import time
from PyQt6.QtCore import QObject, pyqtSignal, pyqtSlot, QVariant, QThread
from core.serial_worker import SerialWorker
from core.ai_client import AIClient
from core.rag_knowledge import (
    INDIAN_HIGHWAY_CONTEXT, CRASH_DISPATCH_TEMPLATE, 
    REJECTION_MESSAGE, EMERGENCY_KEYWORDS,
    match_scenario, CRASH_RESPONSE
)

class AiHardwareWorker(QThread):
    response_ready = pyqtSignal(str)
    
    def __init__(self, ai_client, prompt, sys_prompt):
        super().__init__()
        self.ai = ai_client
        self.prompt = prompt
        self.sys_prompt = sys_prompt
        
    def run(self):
        res = self.ai.generate_response(self.prompt, self.sys_prompt)
        # Safely enforce the 150 character limit
        if len(res) > 150:
            res = res[:147] + "..."
        self.response_ready.emit(res)

class NhaiServer(QObject):
    alerts_updated = pyqtSignal(QVariant)
    serial_updated = pyqtSignal(str)
    serial_status = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.alerts = []
        self.ai = AIClient()
        self._last_event_key = None
        self._last_event_time = 0
        self._COOLDOWN_SECONDS = 10  # Ignore duplicate events within 10 seconds
        
        # Hardware Integration Loop
        self.serial_worker = SerialWorker()
        self.serial_worker.raw_output_received.connect(self.serial_updated)
        self.serial_worker.connection_status.connect(self.serial_status)
        self.serial_worker.parsed_data_received.connect(self.process_hardware_event)
        self.serial_worker.start()

    def _is_duplicate(self, event_key: str) -> bool:
        """Returns True if this event is a duplicate (same key within cooldown window)."""
        now = time.time()
        if event_key == self._last_event_key and (now - self._last_event_time) < self._COOLDOWN_SECONDS:
            print(f"[Dedup] Ignoring duplicate event: {event_key}")
            return True
        self._last_event_key = event_key
        self._last_event_time = now
        return False

    def process_hardware_event(self, data: dict):
        if "collision" in data and data["collision"] == True:
            # Build a unique key for deduplication
            event_key = f"crash_{data['coordinate']}_{data['occupants']}"
            if self._is_duplicate(event_key):
                return
            
            # ── CRASH DETECTED: Auto-dispatch to stakeholders ──
            dispatch_msg = CRASH_DISPATCH_TEMPLATE.format(
                coordinate=data['coordinate'],
                rsu_node=data['rsu_node'],
                occupants=data['occupants']
            )
            print(dispatch_msg)
            self.add_update("🚨 CRASH ALERT", f"RSU {data['rsu_node']} @ {data['coordinate']} | {data['occupants']} occupants | Hospital+Police notified")
            
            # Use deterministic crash response (no AI delay)
            self.sendSerialMessage("RAAM: " + CRASH_RESPONSE)
            
        elif "text" in data:
            driver_text = data["text"].strip()
            
            # Immediately kill empty, tiny, or our own echoed messages
            if len(driver_text) < 3 or "RAAM:" in driver_text or "RAAM" == driver_text:
                return
            
            # Deduplicate repeated text messages
            event_key = f"text_{driver_text[:30]}"
            if self._is_duplicate(event_key):
                return
            
            # ── HARDCODED PRE-FILTER using centralized keyword list ──
            is_emergency = any(kw in driver_text.lower() for kw in EMERGENCY_KEYWORDS)
            
            if not is_emergency:
                self.sendSerialMessage(REJECTION_MESSAGE)
                return
            
            # Log it as an alert on the NHAI dashboard
            self.add_update("⚠️ DRIVER DISTRESS", f"Message: {driver_text[:60]} | Coordinates shared with responders")
            
            # ── TRY SCENARIO TEMPLATES FIRST (instant, always correct) ──
            template_response = match_scenario(driver_text)
            if template_response:
                self.sendSerialMessage("RAAM: " + template_response)
                return
            
            # ── FALLBACK TO AI MODEL for unrecognized scenarios ──
            prompt = (
                f"A driver on an Indian National Highway sent this distress message: '{driver_text}'. "
                f"Their coordinates have been auto-shared with hospital (108), police (100), and NHAI (1033). "
                f"Start with 'Namaste'. Reassure them warmly. Give one practical tip. Max 2 sentences under 150 characters."
            )
            sys_prompt = INDIAN_HIGHWAY_CONTEXT
            
            self.ai_worker = AiHardwareWorker(self.ai, prompt, sys_prompt)
            self.ai_worker.response_ready.connect(lambda res: self.sendSerialMessage("RAAM: " + res))
            self.ai_worker.start()

    def add_update(self, title, message):
        alert = {
            "title": title,
            "message": message,
            "timestamp": datetime.datetime.now().strftime("%H:%M:%S")
        }
        self.alerts.insert(0, alert)
        self.alerts_updated.emit(self.alerts)

    @pyqtSlot(result=QVariant)
    def getAlerts(self):
        return self.alerts

    @pyqtSlot()
    def triggerSos(self):
        self.add_update("EMERGENCY SOS", "Critical breakdown. OBD codes: P0300 (Random Misfire).")

    @pyqtSlot(str)
    def sendSerialMessage(self, message):
        self.serial_worker.send_data(message)
