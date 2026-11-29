# 🚑 AEGIS-108 | Autonomous Emergency Response & Hospital Coordination Platform

> **Saving the Golden Hour with Zero-Delay Multi-Device Coordination.**  
> A tri-role, real-time emergency triage, ambulance navigation, and hospital ER command center platform designed to eliminate emergency response delays.

---

## 🌟 Key Features & Tri-Role System

AEGIS-108 synchronizes three independent real-time interfaces simultaneously across laptops and smartphones:

### 1. 📱 Surface 1: Citizen Emergency Mobile Portal (`/report`)
- **1-Tap Voice / GPS SOS:** Instantly sends emergency alerts with live GPS coordinates (`curLat, curLng`).
- **Live ER Audio & Spoken First-Aid:** Uses Web Speech Synthesis (`SpeechSynthesisUtterance`) to speak lifesaving first-aid instructions aloud at 100% volume in **English**, **Hinglish**, or **Hindi**.
- **2-Way Emergency Intercom:** Allows caller and hospital doctor to exchange live voice audio and messages.
- **Live Ambulance Tracker:** Displays assigned ambulance's live location, distance (km), and real-time ETA.

### 2. 🏥 Surface 2: Hospital ER Command Console (`/hospital`)
- **Continuous Red Siren Alarm:** Loud wailing audio siren (`Web Audio API` oscillator) and flashing Code Red popup upon incoming emergency reports.
- **Tactical Real-Time Map:** Leaflet.js dark tactical map with live GPS tracking of the ambulance en route to incident scene and hospital.
- **Live 2-Way Walkie-Talkie & TTS Dispatcher:** Type custom messages or click 1-tap medical presets that immediately speak aloud on the citizen's smartphone.
- **Resource Reservation:** Confirms ICU beds, neurosurgeons, trauma bays, and blood units before ambulance arrival.

### 3. 🚑 Surface 3: Ambulance Driver & Paramedic HUD (`/driver`)
- **Turn-by-Turn Navigation:** Displays accident route and hospital drop-off path.
- **4-Stage Trip Progression:** `En Route to Accident` ➔ `Patient in Ambulance` ➔ `En Route to Hospital` ➔ `Handover Done`.
- **Live ECG & Telemetry Stream:** Streams real-time simulated ECG waveforms, Heart Rate, SpO2, and Blood Pressure straight to receiving doctors.

---

## 🛠️ Architecture & Tech Stack

- **Backend:** Pure Python Threaded HTTP Server (`http.server.ThreadingHTTPServer`) — **Zero npm or external package dependencies needed!**
- **Frontend:** HTML5, Tailwind CSS, Leaflet.js Maps, FontAwesome 6, Web Audio API, Web Speech Synthesis.
- **Triage AI:** Deterministic sub-millisecond triage engine + optional Gemini AI integration for trauma, cardiac, burn, and respiratory classification.
- **Networking:** Multi-device Wi-Fi/Hotspot sync with automatic IP detection.

---

## 🚀 Getting Started

### Prerequisites
- Python 3.8+ installed on your system.
- Git (optional, for version control).

### Running the Platform

1. **Option A: 1-Click Launch (Windows)**
   Double-click `start_aegis108.bat`. It will automatically:
   - Start the server on port `3000`.
   - Open Hospital ER Command (`http://localhost:3000/hospital`).
   - Open Driver HUD (`http://localhost:3000/driver`).
   - Open Main Portal (`http://localhost:3000`).

2. **Option B: Manual Terminal Launch**
   ```bash
   python server.py
   ```

3. **Accessing on Smartphone (Same Wi-Fi / Hotspot)**
   - Check your local IP in console (e.g. `10.112.230.188`).
   - Open in your mobile browser:
     - **Citizen SOS:** `http://<YOUR_LOCAL_IP>:3000/report`
     - **Driver HUD:** `http://<YOUR_LOCAL_IP>:3000/driver`

---

## 📁 Project Structure

```
lifelink-ai/
├── public/
│   ├── index.html                  # Main Tri-Role Portal
│   ├── hospital.html               # Hospital ER Command Center
│   ├── driver.html                 # Ambulance Driver & Paramedic HUD
│   ├── reporter.html               # Citizen Mobile Emergency Portal
│   └── hero-hospital-ambulance.jpg # High-resolution hero graphic
├── server.py                       # High-performance threaded backend server
├── start_aegis108.bat              # 1-Click Windows launch script
├── .gitignore                      # Git ignore file
└── README.md                       # Comprehensive documentation
```

---

## 📄 License
MIT License. Built for emergency healthcare innovation.
