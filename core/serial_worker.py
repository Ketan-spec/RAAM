import serial
import time
from PyQt6.QtCore import QThread, pyqtSignal
from serial_db_logger import parse_and_insert, setup_database, SERIAL_PORT, BAUD_RATE

class SerialWorker(QThread):
    raw_output_received = pyqtSignal(str)
    connection_status = pyqtSignal(str)
    parsed_data_received = pyqtSignal(dict)

    def __init__(self):
        super().__init__()
        self.running = True
        self.ser = None

    def run(self):
        conn = setup_database()
        
        while self.running:
            try:
                if self.ser is None or not self.ser.is_open:
                    print(f"[SerialWorker] Attempting to connect to {SERIAL_PORT}...")
                    self.ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=0.1)
                    self.connection_status.emit(f"Connected to {SERIAL_PORT}")
                    print(f"[SerialWorker] Connected successfully!")
                
                if self.ser.in_waiting > 0:
                    line = self.ser.readline().decode('utf-8', errors='ignore').strip()
                    if line:
                        self.raw_output_received.emit(line)
                        parsed_data = parse_and_insert(line, conn)
                        if parsed_data:
                            print(f"[SerialWorker] Parsed data: {parsed_data}")
                            self.parsed_data_received.emit(parsed_data)
                time.sleep(0.01)
                    
            except serial.SerialException as e:
                self.connection_status.emit(f"Serial Error: {e}")
                print(f"[SerialWorker] Serial error: {e}. Retrying in 3s...")
                self.ser = None
                time.sleep(3)
            except Exception as e:
                print(f"[SerialWorker] Unexpected error: {e}")
                time.sleep(1)
        
        conn.close()
        if self.ser and self.ser.is_open:
            self.ser.close()

    def send_data(self, data: str):
        if self.ser and self.ser.is_open:
            if not data.endswith('\n'):
                data += '\n'
            self.ser.write(data.encode('utf-8'))
            self.raw_output_received.emit(f"➜ Sent: {data.strip()}")
        else:
            print("[SerialWorker] Cannot send - serial port not connected")

    def stop(self):
        self.running = False
        self.wait()
