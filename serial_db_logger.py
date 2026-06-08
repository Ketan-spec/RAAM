import serial
import sqlite3
import time

# ==========================================
# 🔴 CONFIGURATION
# Replace with your actual ESP8266 COM Port 
# Windows: "COM3", "COM4", etc.
# macOS: "/dev/tty.usbserial-0001" or similar
# ==========================================
SERIAL_PORT = "/dev/cu.usbserial-0001" 
BAUD_RATE = 115200
DB_FILE = "esp_telemetry.db"

def setup_database():
    """Create the SQLite database and table if it doesn't already exist."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            rsu_node TEXT,
            coordinate TEXT,
            car_collision BOOLEAN,
            occupants INTEGER
        )
    ''')
    conn.commit()
    return conn

def parse_and_insert(raw_line, conn):
    """
    Parses serial input from ESP8266. Handles multiple formats:
    - Collision: "📩 Received: Node:3 | Coord:(111,111) | Collision:1 | Occupants:4"
    - Text with emoji: "📩 Received: hello"
    - Text without emoji: "Received: hello"  
    - Plain text: "hello"
    """
    # Debug: show every raw line coming in
    print(f"[Parser] Raw: '{raw_line}'")
    
    # Ignore boot logs, our own sent messages, and AI echo responses
    skip_patterns = ["ESP-NOW", "ready", "RAAM:", "➜ Sent:"]
    for pattern in skip_patterns:
        if pattern in raw_line:
            print(f"[Parser] Skipped (matched '{pattern}')")
            return None
    
    # Strip common prefixes to get clean content
    clean = raw_line
    # Remove emoji prefix
    if "📩" in clean:
        clean = clean.replace("📩", "").strip()
    # Remove "Received:" prefix
    if clean.lower().startswith("received:"):
        clean = clean.split(":", 1)[1].strip()
    # Remove "[Node X]" prefix
    if clean.startswith("[") and "]" in clean:
        clean = clean.split("]", 1)[1].strip()
    
    try:
        # ── COLLISION DATA: has pipe-separated fields ──
        if "|" in clean and ("Node:" in clean or "Coord:" in clean or "Collision:" in clean):
            rsu_node = "Unknown"
            coordinate = "Unknown"
            collision = False
            occupants = 0
            
            parts = [p.strip() for p in clean.split('|')]
            for part in parts:
                if "Node:" in part:
                    rsu_node = part.split("Node:")[1].strip()
                elif "Coord:" in part:
                    coordinate = part.split("Coord:")[1].strip()
                elif "Collision:" in part:
                    val = part.split("Collision:")[1].strip().lower()
                    collision = (val == '1' or val == 'true')
                elif "Occupants:" in part:
                    occupants = int(part.split("Occupants:")[1].strip())
                    
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO incidents (rsu_node, coordinate, car_collision, occupants)
                VALUES (?, ?, ?, ?)
            ''', (rsu_node, coordinate, collision, occupants))
            conn.commit()
            
            print(f"✅ DB INSERT -> RSU: {rsu_node} | Coord: {coordinate} | Collision: {collision} | Occupants: {occupants}")
            return {"rsu_node": rsu_node, "coordinate": coordinate, "collision": collision, "occupants": occupants}
        
        # ── TEXT MESSAGE: anything else that has content ──
        elif len(clean) >= 3:
            print(f"[Parser] Text message: '{clean}'")
            return {"text": clean}
            
    except Exception as e:
        print(f"⚠️ Parsing Error on line: '{raw_line}' -> {e}")
        
    return None

def main():
    print(f"Initializing Database: {DB_FILE}...")
    conn = setup_database()
    
    print(f"Connecting to ESP8266 on {SERIAL_PORT}...")
    try:
        # Open the Serial connection to the ESP8266 bridging to the laptop
        ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
        print("Connected! Listening for ESP-NOW telemetry data...")
        
        while True:
            if ser.in_waiting > 0:
                line = ser.readline().decode('utf-8', errors='ignore').strip()
                if line:
                    print(f"Raw Arduino Output: {line}")
                    parse_and_insert(line, conn)
                    
            time.sleep(0.05)
            
    except serial.SerialException as e:
        print(f"❌ Error connecting to serial port: {e}")
        print("Make sure you changed SERIAL_PORT in the code to the correct port (e.g., COM3 or /dev/tty...).")
    except KeyboardInterrupt:
        print("\nStopping logger.")
    finally:
        conn.close()

if __name__ == "__main__":
    main()
