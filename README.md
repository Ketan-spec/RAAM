# 🚨 RAAM: Road Accident & Alert Management System

> **Bridging the "Golden Hour" gap on Indian National Highways through edge hardware integration, local RAG scenario matching, and peer-to-peer emergency networks.**

---

## 📌 The Real-World Problem

Every year, thousands of lives are lost on Indian highways due to delayed emergency response times. In critical events like high-speed collisions, the first **60 minutes** (known as the **Golden Hour**) are vital to saving lives. 

### Key Challenges:
- **Delayed Crash Detection:** Authorities often learn about crashes only when passing drivers spot them or victims manage to call for help.
- **Communication Failures:** Stranded drivers face anxiety, lack of network coverage, or don't know the exact local numbers for NHAI, ambulances, or police.
- **Off-grid Zones:** Isolated stretches of national highways have poor cloud connectivity, causing purely cloud-dependent emergency systems to fail.
- **Information Inaccuracy:** Emergency responders often don't receive exact coordinates, RSU node locations, or vehicle occupant numbers.

---

## 💡 The Solution: RAAM

**RAAM** is an intelligent, hardware-integrated highway safety dashboard and emergency dispatcher designed to minimize response times. By combining hardware sensors (simulated via serial communications from Roadside Units) and intelligent local pre-filtering, RAAM acts as a dependable lifeline.

```mermaid
graph TD
    A[Edge Sensors / RSU Node] -->|Serial Data| B(RAAM Serial Worker)
    B --> C{Collision?}
    C -->|Yes| D[🚨 CRASH EVENT: Auto-dispatch to 108/100/1033 + Direct Serial Response]
    C -->|No: Driver Text| E{Keyword Pre-filter}
    E -->|Matches Scenario| F[Instant Local Template Response]
    E -->|Unmatched Emergency| G[Fallback AI Model: Gemini API]
    E -->|Non-Highway/Spam| H[Rejection Message]
    
    B --> I[PyQt6 / QML Dashboard UI]
    J[Network Peers: Laptop B] -->|HTTP Post Alert| K[NhaiHttpServer]
    K --> I
    L[Driver Voice Input] -->|SpeechToText| I
```

---

## ✨ Key Features

1. **Edge Crash Detection & Dispatch**
   - Automatically parses incoming sensor data from Roadside Units (RSU).
   - Instant auto-notifying and logging for **District Hospitals (108)**, **Highway Police (100)**, and the **NHAI Control Room (1033)**.
   - Immediate feedback sent back to the hardware node to reassure occupants.

2. **RAG-based Scenario Matching (Zero-Latency)**
   - Locally pre-filters driver messages against common highway breakdown events (flat tires, engine overheating, fuel depletion, fire, animal on road).
   - Delivers *instant* pre-crafted safety protocols without waiting for API calls.

3. **Intelligent Fallback AI**
   - Uses a custom LLM client as a fallback to construct warm, empathetic, and culturally appropriate (*"Namaste"*) safety instructions under 150 characters.

4. **Peer-to-Peer local Network Alerts**
   - Hosts a local HTTP server that allows nearby emergency terminals (e.g., adjacent highway booths or other patrol vehicles) to dispatch incoming crash incidents instantly.

5. **Built-in Voice Assistant**
   - Enables hands-free interactions using automated text-to-speech and speech recognition.

---

## 🛠️ Technology Stack

- **Frontend Interface:** PyQt6 & QML (Qt Quick)
- **Backend Core:** Python 3.x
- **Hardware Protocol:** PySerial
- **Networking:** Python HTTP server, Requests
- **Audio & Speech:** SpeechRecognition, PyAudio, PyTTSx3
- **AI Core:** Google Gemini API (via custom client)

---

## 🚀 Setup & Execution

### 1. Prerequisites
Ensure you have PyAudio dependencies installed on your system. For macOS:
```bash
brew install portaudio
```

### 2. Install Dependencies
Always install the project requirements in your virtual environment:
```bash
./venv/bin/pip install -r requirements.txt
```

### 3. Running the Application
Launch the main dashboard using your virtual environment's Python interpreter:
```bash
./venv/bin/python -u main.py
```

---

## 📂 Codebase Structure
* `main.py` - Application bootstrap and service orchestrator.
* `core/`
  * `nhai_server.py` - Core business logic, hardware parsing, and event dispatcher.
  * `rag_knowledge.py` - Pre-set highway rescue scenarios, local templates, and safety responses.
  * `serial_worker.py` - Handles connection and data transfer with the RSU hardware.
  * `http_server.py` - Inter-node HTTP communication.
  * `voice_assistant.py` - Text-to-speech and microphone/voice handler.
  * `ai_client.py` - Gemini LLM interface.
* `qml/` - Premium layout and dashboard user interface components.
