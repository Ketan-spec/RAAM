import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from PyQt6.QtCore import QThread, pyqtSignal
from core.ai_client import AIClient
from core.config import SERVER_PORT
from core.rag_knowledge import (
    INDIAN_HIGHWAY_CONTEXT, REJECTION_MESSAGE, EMERGENCY_KEYWORDS
)

class EmergencyRequestHandler(BaseHTTPRequestHandler):
    server_node = None

    def do_POST(self):
        if self.path == '/api/emergency':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data)
            
            driver_text = data.get("text", "")
            
            # ── HARDCODED PRE-FILTER using centralized keyword list ──
            is_emergency = any(kw in driver_text.lower() for kw in EMERGENCY_KEYWORDS)
            
            if not is_emergency and len(driver_text) > 4:
                ai_response = REJECTION_MESSAGE
            else:
                sys_prompt = INDIAN_HIGHWAY_CONTEXT
                prompt = (
                    f"A driver on an Indian National Highway sent this voice distress message: '{driver_text}'. "
                    f"Their coordinates have already been auto-shared with the nearest hospital (108), highway police (100), and NHAI helpline (1033). "
                    f"Reassure them warmly that help is on the way, and give one short practical tip for their specific situation. Max 2 sentences."
                )
                
                ai_response = EmergencyRequestHandler.server_node.ai.generate_response(prompt, sys_prompt)
            
            # Safely enforce the 150 character limit
            if len(ai_response) > 150:
                ai_response = ai_response[:147] + "..."
                
            # Emit signal securely back to the main GUI thread to update Dashboard
            EmergencyRequestHandler.server_node.new_alert.emit(driver_text, ai_response)
            
            try:
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                
                response_payload = {"response": ai_response}
                self.wfile.write(json.dumps(response_payload).encode())
            except (ConnectionResetError, BrokenPipeError):
                print("[HTTP] Client disconnected before response was sent (timeout on their end)")
        else:
            self.send_response(404)
            self.end_headers()
    
    def log_message(self, format, *args):
        # Suppress default HTTP logging noise
        pass

class NhaiHttpServer(QThread):
    new_alert = pyqtSignal(str, str) # driver_text, ai_response

    def __init__(self):
        super().__init__()
        self.ai = AIClient()
        EmergencyRequestHandler.server_node = self

    def run(self):
        server_address = ('0.0.0.0', SERVER_PORT)
        try:
            httpd = HTTPServer(server_address, EmergencyRequestHandler)
            print(f"NHAI Background Network Server running on 0.0.0.0:{SERVER_PORT}...")
            httpd.serve_forever()
        except OSError as e:
            print(f"Server port {SERVER_PORT} might be in use or unavailable: {e}")
