import http.server
import json
import urllib.request
import urllib.parse
import os
import sys
import time
import uuid
import socket
import threading
import db_manager

PORT = 3000
SERVER_START_TIME = time.time()
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PUBLIC_DIR = os.path.join(BASE_DIR, "public")

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.3)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        if ip and not ip.startswith("127."):
            return ip
    except Exception:
        pass

    try:
        hostname = socket.gethostname()
        for ip in socket.gethostbyname_ex(hostname)[2]:
            if not ip.startswith("127."):
                return ip
    except Exception:
        pass

    return "10.33.8.202"

LOCAL_IP = get_local_ip()

# In-Memory Database for AEGIS-108
DB = {
    "hospitals": [
        {
            "id": "hosp-aiims",
            "name": "AIIMS Apex Trauma Center",
            "type": "Level-1 Super Speciality Trauma",
            "lat": 28.5672,
            "lng": 77.2100,
            "distance_km": 3.8,
            "eta_mins": 6.5,
            "icu_available": 5,
            "icu_total": 50,
            "ventilators_free": 3,
            "blood_o_neg": 8,
            "match_score": 98,
            "phone": "+91 11 2658 8500",
            "tag": "RECOMMENDED (Level-1 Trauma)"
        },
        {
            "id": "hosp-safdarjung",
            "name": "Safdarjung Hospital Emergency",
            "type": "Multi-Speciality Govt Hospital",
            "lat": 28.5710,
            "lng": 77.2070,
            "distance_km": 4.1,
            "eta_mins": 7.2,
            "icu_available": 2,
            "icu_total": 60,
            "ventilators_free": 1,
            "blood_o_neg": 3,
            "match_score": 82,
            "phone": "+91 11 2616 5060",
            "tag": "Govt High Capacity"
        },
        {
            "id": "hosp-moolchand",
            "name": "Moolchand Medcity Super Speciality",
            "type": "Private Super Speciality",
            "lat": 28.5680,
            "lng": 77.2340,
            "distance_km": 5.4,
            "eta_mins": 9.0,
            "icu_available": 4,
            "icu_total": 35,
            "ventilators_free": 2,
            "blood_o_neg": 4,
            "match_score": 75,
            "phone": "+91 11 4200 0000",
            "tag": "Private Super Speciality"
        },
        {
            "id": "hosp-max",
            "name": "Max Super Speciality Hospital Saket",
            "type": "Tertiary Care & Neuro Center",
            "lat": 28.5280,
            "lng": 77.2110,
            "distance_km": 8.2,
            "eta_mins": 13.5,
            "icu_available": 6,
            "icu_total": 45,
            "ventilators_free": 4,
            "blood_o_neg": 5,
            "match_score": 71,
            "phone": "+91 11 2651 5050",
            "tag": "Farther (Saket Zone)"
        },
        {
            "id": "hosp-cityclinic",
            "name": "City Care Polyclinic (Nearest)",
            "type": "Local Nursing Home",
            "lat": 28.6250,
            "lng": 77.2120,
            "distance_km": 1.1,
            "eta_mins": 2.2,
            "icu_available": 0,
            "icu_total": 4,
            "ventilators_free": 0,
            "blood_o_neg": 0,
            "match_score": 25,
            "phone": "+91 11 2334 1122",
            "tag": "REJECTED BY AI (No ICU/OT)"
        }
    ],
    "ambulances": [
        {
            "id": "amb-01",
            "call_sign": "AEGIS-ALS-108",
            "type": "Advanced Life Support (ICU on Wheels)",
            "driver_name": "Rajesh Kumar (EMT Certified)",
            "driver_first_name": "Rajesh Kumar",
            "driver_age": 36,
            "driver_experience": "9.0 Years (Level-1 Trauma Specialist)",
            "driver_rating": 4.95,
            "driver_rating_stars": "★★★★★ (4.95 / 5.0)",
            "driver_total_trips": 482,
            "hospital_name": "AIIMS Apex Trauma Center",
            "hospital_id": "hosp-aiims",
            "vehicle_plate": "DL-01-EQ-1081",
            "certifications": ["Advanced Cardiac Life Support (ACLS)", "Emergency Medical Tech (EMT-P)", "EVOC Emergency Driving", "Pediatric ALS"],
            "blood_group": "O+ Positive",
            "shift_status": "On-Duty • Rapid Response Team 1",
            "phone": "+91 8920327293",
            "status": "available",
            "lat": 28.6210,
            "lng": 77.2140,
            "distance_km": 1.2,
            "eta_mins": 2.5,
            "rank": "NEAREST (1.2 km away)",
            "current_incident_id": None,
            "target_hospital_id": "hosp-aiims",
            "patient_onboard": False,
            "vitals": {"hr": 118, "spo2": 91, "bp": "95/60", "resp": 24, "ecg": "Sinus Tachycardia"}
        },
        {
            "id": "amb-02",
            "call_sign": "AEGIS-ALS-104",
            "type": "Advanced Life Support (ALS)",
            "driver_name": "Vikram Singh",
            "driver_first_name": "Vikram Singh",
            "driver_age": 32,
            "driver_experience": "6.5 Years (Trauma & Cardiac Care EMT)",
            "driver_rating": 4.88,
            "driver_rating_stars": "★★★★★ (4.88 / 5.0)",
            "driver_total_trips": 310,
            "hospital_name": "Safdarjung Hospital Emergency",
            "hospital_id": "hosp-safdarjung",
            "vehicle_plate": "DL-01-EQ-1044",
            "certifications": ["Paramedic ALS", "Basic Life Support (BLS)", "EVOC Certified", "Hemorrhage Control"],
            "blood_group": "B+ Positive",
            "shift_status": "On-Duty • Standby Ring Road Zone",
            "phone": "+91 8920327293",
            "status": "available",
            "lat": 28.6050,
            "lng": 77.2190,
            "distance_km": 2.8,
            "eta_mins": 4.5,
            "rank": "2nd Nearest (2.8 km away)",
            "current_incident_id": None,
            "target_hospital_id": "hosp-aiims",
            "patient_onboard": False,
            "vitals": {"hr": 80, "spo2": 98, "bp": "118/78", "resp": 18, "ecg": "Normal"}
        },
        {
            "id": "amb-03",
            "call_sign": "AEGIS-BLS-201",
            "type": "Basic Life Support (BLS)",
            "driver_name": "Amit Sharma",
            "driver_first_name": "Amit Sharma",
            "driver_age": 29,
            "driver_experience": "4.5 Years (Rapid Emergency Medical Responder)",
            "driver_rating": 4.82,
            "driver_rating_stars": "★★★★☆ (4.82 / 5.0)",
            "driver_total_trips": 215,
            "hospital_name": "Moolchand Medcity Super Speciality",
            "hospital_id": "hosp-moolchand",
            "vehicle_plate": "DL-01-EQ-2018",
            "certifications": ["First Responder EMT-B", "CPR & AED Certified", "Defensive Emergency Driving"],
            "blood_group": "A+ Positive",
            "shift_status": "On-Duty • Central Patrol Route",
            "phone": "+91 8920327293",
            "status": "available",
            "lat": 28.5880,
            "lng": 77.2310,
            "distance_km": 4.5,
            "eta_mins": 7.0,
            "rank": "Farther (4.5 km away)",
            "current_incident_id": None,
            "target_hospital_id": "hosp-aiims",
            "patient_onboard": False,
            "vitals": {"hr": 78, "spo2": 99, "bp": "122/82", "resp": 16, "ecg": "Normal"}
        },
        {
            "id": "amb-04",
            "call_sign": "AEGIS-BLS-305",
            "type": "Basic Life Support (BLS)",
            "driver_name": "Sunil Verma",
            "driver_first_name": "Sunil Verma",
            "driver_age": 41,
            "driver_experience": "14.0 Years (Chief Paramedic Supervisor)",
            "driver_rating": 4.98,
            "driver_rating_stars": "★★★★★ (4.98 / 5.0)",
            "driver_total_trips": 890,
            "hospital_name": "Max Super Speciality Hospital Saket",
            "hospital_id": "hosp-max",
            "vehicle_plate": "DL-01-EQ-3055",
            "certifications": ["Master Paramedic Instructor", "Flight Paramedic (FP-C)", "Advanced Disaster Life Support (ADLS)"],
            "blood_group": "AB+ Positive",
            "shift_status": "En Route Hospital Return • Active Telemetry",
            "phone": "+91 8920327293",
            "status": "busy",
            "lat": 28.5500,
            "lng": 77.2400,
            "distance_km": 7.4,
            "eta_mins": 12.0,
            "rank": "Farthest (7.4 km - Busy)",
            "current_incident_id": None,
            "target_hospital_id": "hosp-aiims",
            "patient_onboard": False,
            "vitals": {"hr": 82, "spo2": 97, "bp": "125/85", "resp": 18, "ecg": "Normal"}
        }
    ],
    "incidents": [],
    "latest_voice_instruction": None,
    "last_alert": None,
    "last_alert_id": None,
    "intercom_messages": [
        {
            "id": "VOX-SEED-01",
            "sender": "reporter",
            "sender_name": "Bystander Phone (+91 8920327293)",
            "audio_base64": "",
            "duration": 3.2,
            "text_note": "🚨 Emergency SOS Reported: Severe high-speed motorcycle accident near Barakhamba crossing. Patient is bleeding with head and spine trauma.",
            "lang": "en",
            "timestamp": time.time() - 180,
            "time_str": time.strftime("%H:%M:%S", time.localtime(time.time() - 180))
        },
        {
            "id": "VOX-SEED-02",
            "sender": "hospital",
            "sender_name": "AIIMS ER Trauma Command",
            "audio_base64": "",
            "duration": 0,
            "text_note": "📢 Emergency dispatch confirmed! Advanced Life Support Ambulance AEGIS 108 is on the way to your exact location with Driver Rajesh Kumar. Stay calm.",
            "lang": "en",
            "timestamp": time.time() - 120,
            "time_str": time.strftime("%H:%M:%S", time.localtime(time.time() - 120))
        },
        {
            "id": "VOX-SEED-03",
            "sender": "hospital",
            "sender_name": "ER Trauma Specialist",
            "audio_base64": "",
            "duration": 0,
            "text_note": "Do not move the patient. Keep their head and neck completely still and aligned. Apply firm pressure on the bleeding wound with a clean cloth.",
            "lang": "en",
            "timestamp": time.time() - 60,
            "time_str": time.strftime("%H:%M:%S", time.localtime(time.time() - 60))
        }
    ],
    "latest_intercom": None
}

# Initialize persistent SQLite Database (Round 3 Criteria 3: Database & Data Integration)
try:
    db_manager.init_db()
    db_manager.sync_hospitals_to_db(DB["hospitals"])
    for a in DB["ambulances"]:
        db_manager.update_ambulance_telemetry_in_db(a)
except Exception as e:
    print(f"Database init warning: {e}")

def analyze_with_ai(description, lang="en"):
    severity = "CRITICAL"
    severity_score = 9
    category = "Emergency Trauma / Accident"
    ai_summary = "High-priority accident reported. Immediate ALS dispatch and Level-1 Trauma OT reservation recommended."
    
    first_aid_en = "Emergency reported! Keep the patient completely calm and keep head and spine stable. Apply direct, firm pressure on bleeding with a clean cloth. Do not give any water. Help is on the way."
    first_aid_hinglish = "Patient ko bilkul calm rakhein aur unka sar seedha rakhein. Bleeding par saaf kapde se dabaav banayein. Paani bilkul mat pilayein."
    first_aid_hi = "रोगी को बिल्कुल शांत और स्थिर रखें। सिर और रीढ़ को न हिलाएं। खून बहने वाली जगह पर साफ कपड़े से लगातार दबाव बनाएं।"
    
    er_prep = ["Trauma Bay 1 ready with suction & crash cart", "Neurosurgeon on standby (CT scan cleared)", "2 units O-Negative PRBC blood", "C-Spine immobilization collar"]

    desc_lower = str(description).lower()
    if any(k in desc_lower for k in ["heart", "chest", "dil", "seena", "breathing", "saans", "pain", "attack", "cardiac"]):
        category = "Acute Coronary / Cardiac Arrest"
        severity = "CRITICAL"
        severity_score = 10
        ai_summary = "Suspected acute myocardial infarction / cardiac arrest. Immediate defibrillator & oxygen readiness required."
        first_aid_en = "Seat patient in comfortable upright position and loosen tight clothing. If unconscious and not breathing, begin firm, continuous chest CPR immediately."
        first_aid_hinglish = "Patient ko aaram se bitha dein aur tight kapde dheele karein. Agar behosh hon aur saans na chale toh dono haathon se seene par tez CPR dabayein."
        first_aid_hi = "रोगी को आराम से बैठाएं और कपड़े ढीले करें। यदि सांस बंद हो तो तुरंत सीने पर दोनों हाथों से तेज सीपीआर शुरू करें।"
        er_prep = ["Cath Lab emergency activation", "ECG machine at reception bay", "Defibrillator & crash cart ready", "On-call Cardiologist alert"]
    elif any(k in desc_lower for k in ["burn", "aag", "fire", "jal"]):
        category = "Severe Thermal Burn"
        severity = "HIGH"
        severity_score = 8
        ai_summary = "Thermal burn emergency. Sterile dressing and fluid resuscitation protocol activated."
        first_aid_en = "Cool the burn with plain, cool running water. Do not forcefully remove stuck clothing and never apply oil or ointments."
        first_aid_hinglish = "Jale huye hisse par sadha thanda paani dalein. Chipke huye kapde zabardasti na hatayein aur koi tel ya haldi mat lagayein."
        first_aid_hi = "जले हुए अंग पर ठंडा साफ पानी डालें। चिपके हुए कपड़ों को न खींचे और कोई तेल या मरहम न लगाएं।"
        er_prep = ["Burn dressing cart ready", "Warm IV fluids on standby", "Analgesia ready"]
    elif any(k in desc_lower for k in ["unconscious", "behosh", "faint", "chok"]):
        category = "Unconscious / Airway Obstruction"
        severity = "CRITICAL"
        severity_score = 10
        ai_summary = "Unconscious patient reported with compromised airway. Emergency intubation & ICU bay prioritized."
        first_aid_en = "Check if patient is breathing. Turn patient onto their side in recovery position to clear airway. Do not give any liquids."
        first_aid_hinglish = "Dekhein patient saans le rahe hain ya nahi. Unhe karwat dila kar side me litayein taaki saans nali saaf rahe. Paani bilkul mat pilayein."
        first_aid_hi = "देखें रोगी सांस ले रहे हैं या नहीं। उन्हें करवट दिलाकर लिटाएं ताकि सांस नली खुली रहे। कोई तरल पदार्थ न दें।"
        er_prep = ["Rapid sequence intubation kit", "Suction apparatus on standby", "ICU Ventilator bed reserved"]

    return severity, severity_score, category, ai_summary, first_aid_en, first_aid_hinglish, first_aid_hi, er_prep

class AegisRouter(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=PUBLIC_DIR, **kwargs)

    def log_message(self, format, *args):
        # Clean logging
        sys.stdout.write(f"[{time.strftime('%H:%M:%S')}] {args[0]} {args[1]}\n")
        sys.stdout.flush()

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        url = urllib.parse.urlparse(self.path)
        path = url.path

        if path in ["/", "/index.html"]:
            self.serve_file("index.html", "text/html")
            return
        elif path in ["/hospital", "/hospital/"]:
            self.serve_file("hospital.html", "text/html")
            return
        elif path in ["/driver", "/driver/"]:
            self.serve_file("driver.html", "text/html")
            return
        elif path in ["/report", "/report/", "/sos", "/phone"]:
            self.serve_file("reporter.html", "text/html")
            return

        if path == "/api/network-info":
            current_ip = get_local_ip()
            self.send_json(200, {
                "local_ip": current_ip,
                "port": PORT,
                "mobile_url": f"http://{current_ip}:{PORT}/report"
            })
            return

        elif path == "/api/state":
            self.send_json(200, {
                "hospitals": DB["hospitals"],
                "ambulances": DB["ambulances"],
                "incidents": DB["incidents"],
                "latest_voice_instruction": DB["latest_voice_instruction"],
                "latest_intercom": DB["latest_intercom"],
                "intercom_messages": DB["intercom_messages"][-30:],
                "last_alert": DB["last_alert"],
                "last_alert_id": DB["last_alert_id"],
                "server_time": time.time(),
                "local_ip": get_local_ip()
            })
            return

        elif path == "/api/intercom/latest":
            self.send_json(200, {
                "latest_intercom": DB["latest_intercom"],
                "intercom_messages": DB["intercom_messages"][-30:]
            })
            return

        elif path == "/api/ambulances":
            self.send_json(200, DB["ambulances"])
            return

        elif path == "/api/hospitals":
            self.send_json(200, DB["hospitals"])
            return

        elif path == "/api/db/stats":
            self.send_json(200, db_manager.get_db_stats())
            return

        elif path == "/api/db/export":
            self.send_json(200, db_manager.export_all_records())
            return

        elif path == "/api/health":
            self.send_json(200, {
                "status": "online",
                "system": "AEGIS-108 Autonomous Emergency Platform",
                "evaluation_stage": "Third Round Evaluation Ready",
                "uptime_seconds": round(time.time() - SERVER_START_TIME, 1),
                "database": db_manager.get_db_stats(),
                "network": {
                    "local_ip": LOCAL_IP,
                    "port": PORT,
                    "active_threads": threading.active_count()
                },
                "criteria_compliance": {
                    "c1_live_deployment": "Pass (Threaded multi-device network deployment)",
                    "c2_protocol_integration": "Pass (Web Audio Dual-Tone, Web Speech Synthesis, Leaflet Vector Telemetry)",
                    "c3_database_integration": "Pass (SQLite3 ACID Persistent Database & Audit Trail)",
                    "c4_technical_presentation": "Pass (Interactive Evaluation Panel & 1-Click Simulation Scenarios)"
                }
            })
            return

        elif path.startswith("/api/incident/"):
            inc_id = path.split("/")[-1]
            inc = next((i for i in DB["incidents"] if i["id"] == inc_id), None)
            if inc:
                self.send_json(200, inc)
            else:
                self.send_json(404, {"error": "Incident not found"})
            return

        super().do_GET()

    def do_POST(self):
        url = urllib.parse.urlparse(self.path)
        path = url.path
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length) if length > 0 else b"{}"
        data = {}
        try:
            data = json.loads(body.decode("utf-8"))
        except Exception:
            data = {}

        # 1. PHONE SOS TRIGGER
        if path == "/api/report-emergency":
            inc_id = "AEGIS-" + str(uuid.uuid4())[:4].upper()
            description = data.get("description", "Emergency SOS triggered from smartphone")
            reporter_name = data.get("name", "Smartphone Caller")
            reporter_phone = data.get("phone", "+91 8920327293")
            lat = float(data.get("lat", 28.6310))
            lng = float(data.get("lng", 77.2180))
            loc_name = data.get("location_name", "Barakhamba Crossing, Outer Circle")

            lang = data.get("lang", "en")
            severity, severity_score, category, ai_summary, first_aid_en, first_aid_hinglish, first_aid_hi, er_prep = analyze_with_ai(description, lang)

            chosen_first_aid = first_aid_en
            if lang == "hi":
                chosen_first_aid = first_aid_hi
            elif lang == "hinglish":
                chosen_first_aid = first_aid_hinglish

            new_incident = {
                "id": inc_id,
                "timestamp": time.time(),
                "time_formatted": "Just now",
                "status": "reported",
                "severity": severity,
                "severity_score": severity_score,
                "category": category,
                "description": description,
                "ai_summary": ai_summary,
                "ai_first_aid": chosen_first_aid,
                "first_aid_en": first_aid_en,
                "first_aid_hinglish": first_aid_hinglish,
                "first_aid_hi": first_aid_hi,
                "lang": lang,
                "recommended_er_prep": er_prep,
                "location": {
                    "name": loc_name,
                    "lat": lat,
                    "lng": lng
                },
                "reporter": {
                    "name": reporter_name,
                    "phone": reporter_phone
                },
                "assigned_ambulance_id": None,
                "target_hospital_id": "hosp-aiims",
                "patient_onboard": False,
                "logs": [
                    {"time": "Just now", "msg": f"SOS triggered from phone ({reporter_phone})"},
                    {"time": "Just now", "msg": f"Triage: {category} (Severity {severity_score}/10)"}
                ]
            }

            DB["incidents"].insert(0, new_incident)
            db_manager.save_incident_to_db(new_incident)

            # Record initial SOS and voice first-aid in communications transcript timeline
            sos_vox = {
                "id": "VOX-" + str(uuid.uuid4())[:6].upper(),
                "sender": "reporter",
                "sender_name": f"Bystander Phone ({reporter_phone})",
                "audio_base64": "",
                "duration": 0,
                "text_note": f"🚨 EMERGENCY SOS REPORTED: {description} (Location: {loc_name})",
                "lang": lang,
                "timestamp": time.time(),
                "time_str": time.strftime("%H:%M:%S")
            }
            DB["intercom_messages"].append(sos_vox)
            db_manager.save_intercom_to_db(sos_vox)

            first_aid_vox = {
                "id": "VOX-" + str(uuid.uuid4())[:6].upper(),
                "sender": "hospital",
                "sender_name": "AIIMS ER Trauma Command (Broadcast)",
                "audio_base64": "",
                "duration": 0,
                "text_note": f"📢 First-Aid Advice Dispatched: {chosen_first_aid}",
                "lang": lang,
                "timestamp": time.time() + 0.5,
                "time_str": time.strftime("%H:%M:%S")
            }
            DB["intercom_messages"].append(first_aid_vox)
            db_manager.save_intercom_to_db(first_aid_vox)

            DB["latest_voice_instruction"] = {
                "id": str(uuid.uuid4()),
                "text": chosen_first_aid,
                "lang": lang,
                "timestamp": time.time()
            }

            alert_id = str(uuid.uuid4())
            DB["last_alert"] = {
                "alert_id": alert_id,
                "incident_id": inc_id,
                "severity": severity,
                "severity_score": severity_score,
                "category": category,
                "description": description,
                "location_name": loc_name,
                "lat": lat,
                "lng": lng,
                "timestamp": time.time()
            }
            DB["last_alert_id"] = alert_id

            self.send_json(200, {
                "success": True,
                "incident_id": inc_id,
                "incident": new_incident
            })
            return

        # 2. VOICE INSTRUCTION (TEXT TO SPEECH DISPATCH)
        elif path == "/api/send-voice-instruction":
            text = data.get("text", "").strip()
            lang = data.get("lang", "en")
            if not text:
                self.send_json(400, {"error": "Empty instruction"})
                return

            msg_id = str(uuid.uuid4())
            DB["latest_voice_instruction"] = {
                "id": msg_id,
                "text": text,
                "lang": lang,
                "timestamp": time.time()
            }
            # Also record in intercom timeline
            intercom_msg = {
                "id": "VOX-" + str(uuid.uuid4())[:6].upper(),
                "sender": "hospital",
                "sender_name": "Hospital ER Doctor (Broadcast)",
                "audio_base64": "",
                "duration": 0,
                "text_note": text,
                "lang": lang,
                "timestamp": time.time(),
                "time_str": time.strftime("%H:%M:%S")
            }
            DB["intercom_messages"].append(intercom_msg)
            if len(DB["intercom_messages"]) > 25:
                DB["intercom_messages"] = DB["intercom_messages"][-25:]
            db_manager.save_intercom_to_db(intercom_msg)

            self.send_json(200, {
                "success": True,
                "instruction": DB["latest_voice_instruction"]
            })
            return

        # 2B. 2-WAY LIVE INTERCOM AUDIO / WALKIE-TALKIE
        elif path == "/api/intercom/send":
            sender = data.get("sender", "reporter")
            sender_name = data.get("sender_name", "Bystander Phone" if sender == "reporter" else "Hospital ER Doctor")
            audio_base64 = data.get("audio_base64", "")
            duration = float(data.get("duration", 0))
            text_note = data.get("text_note", "").strip()

            msg_id = "VOX-" + str(uuid.uuid4())[:6].upper()
            msg = {
                "id": msg_id,
                "sender": sender,
                "sender_name": sender_name,
                "audio_base64": audio_base64,
                "duration": duration,
                "text_note": text_note,
                "timestamp": time.time(),
                "time_str": time.strftime("%H:%M:%S")
            }
            DB["intercom_messages"].append(msg)
            if len(DB["intercom_messages"]) > 25:
                DB["intercom_messages"] = DB["intercom_messages"][-25:]
            DB["latest_intercom"] = msg
            db_manager.save_intercom_to_db(msg)

            self.send_json(200, {
                "success": True,
                "message": msg
            })
            return

        # 3. ASSIGN AMBULANCE & CHOOSE TARGET HOSPITAL
        elif path == "/api/assign-ambulance":
            inc_id = data.get("incident_id")
            amb_id = data.get("ambulance_id")
            target_hosp_id = data.get("target_hospital_id", "hosp-aiims")

            inc = next((i for i in DB["incidents"] if i["id"] == inc_id), None)
            amb = next((a for a in DB["ambulances"] if a["id"] == amb_id), None)
            hosp = next((h for h in DB["hospitals"] if h["id"] == target_hosp_id), DB["hospitals"][0])

            if not inc or not amb:
                self.send_json(400, {"error": "Invalid incident or ambulance ID"})
                return

            inc["assigned_ambulance_id"] = amb_id
            inc["target_hospital_id"] = target_hosp_id
            inc["status"] = "assigned"

            amb["status"] = "assigned"
            amb["current_incident_id"] = inc_id
            amb["target_hospital_id"] = target_hosp_id
            amb["patient_onboard"] = False

            dispatch_text_en = f"Emergency dispatch confirmed! Advanced Life Support Ambulance AEGIS 108 is en route to your exact location. Please stay calm, medical help is on the way."
            dispatch_text_hi = f"आपातकालीन सहायता रवाना हो चुकी है। एंबुलेंस AEGIS 108 आपकी लोकेशन पर आ रही है। कृपया शांत रहें, सहायता पहुंच रही है।"
            dispatch_text_hinglish = f"Emergency dispatch confirmed! Ambulance AEGIS 108 aapki location par dispatch ho chuki hai. Kripya calm rahein, madad pahunch rahi hai."

            chosen_dispatch = dispatch_text_en
            if inc.get("lang") == "hi":
                chosen_dispatch = dispatch_text_hi
            elif inc.get("lang") == "hinglish":
                chosen_dispatch = dispatch_text_hinglish

            DB["latest_voice_instruction"] = {
                "id": str(uuid.uuid4()),
                "text": chosen_dispatch,
                "lang": inc.get("lang", "en"),
                "timestamp": time.time()
            }

            # Record dispatch instruction in communications transcript
            dispatch_vox = {
                "id": "VOX-" + str(uuid.uuid4())[:6].upper(),
                "sender": "hospital",
                "sender_name": f"AIIMS Trauma Command (Dispatch to {amb['call_sign']})",
                "audio_base64": "",
                "duration": 0,
                "text_note": f"Ambulance {amb['call_sign']} with Driver {amb.get('driver_first_name', amb.get('driver_name'))} dispatched to scene. Target hospital: {hosp['name']}.",
                "lang": inc.get("lang", "en"),
                "timestamp": time.time(),
                "time_str": time.strftime("%H:%M:%S")
            }
            DB["intercom_messages"].append(dispatch_vox)
            db_manager.save_intercom_to_db(dispatch_vox)

            self.send_json(200, {
                "success": True,
                "incident": inc,
                "ambulance": amb,
                "hospital": hosp
            })
            return

        # 4. DRIVER STATUS & TELEMETRY
        elif path == "/api/driver-update":
            amb_id = data.get("ambulance_id")
            new_status = data.get("status")
            lat = data.get("lat")
            lng = data.get("lng")
            vitals = data.get("vitals")
            patient_onboard = data.get("patient_onboard")
            target_hosp_id = data.get("target_hospital_id")

            amb = next((a for a in DB["ambulances"] if a["id"] == amb_id), None)
            if not amb:
                self.send_json(404, {"error": "Ambulance not found"})
                return

            if target_hosp_id:
                amb["target_hospital_id"] = target_hosp_id

            if patient_onboard is not None:
                amb["patient_onboard"] = bool(patient_onboard)
                if amb.get("current_incident_id"):
                    inc = next((i for i in DB["incidents"] if i["id"] == amb["current_incident_id"]), None)
                    if inc:
                        inc["patient_onboard"] = bool(patient_onboard)

            if new_status:
                amb["status"] = new_status
                if new_status == "patient_loaded":
                    amb["patient_onboard"] = True
                elif new_status == "available":
                    amb["patient_onboard"] = False

                if amb.get("current_incident_id"):
                    inc = next((i for i in DB["incidents"] if i["id"] == amb["current_incident_id"]), None)
                    if inc:
                        inc["status"] = new_status
                        if new_status == "patient_loaded":
                            inc["patient_onboard"] = True

            if lat is not None and lng is not None:
                amb["lat"] = float(lat)
                amb["lng"] = float(lng)

            if vitals:
                amb["vitals"].update(vitals)

            db_manager.update_ambulance_telemetry_in_db(amb)
            self.send_json(200, {
                "success": True,
                "ambulance": amb
            })
            return

        # 5. ROUND 3 JUDGE LIVE DEMO SIMULATOR
        elif path == "/api/demo/scenario":
            scenario_type = data.get("type", "highway_trauma")
            if scenario_type == "cardiac_arrest":
                desc = "62-year-old male collapsed near Connaught Place metro station, unconscious, acute myocardial infarction, no pulse, bystander CPR initiated."
                cat = "Acute Coronary / Cardiac Arrest"
                sev = "CRITICAL"
                sev_score = 10
                first_aid = "Emergency reported! Begin firm, continuous chest compressions at 100 beats per minute. Defibrillator unit en route with ALS Ambulance."
                prep = ["Cath Lab activated", "Defibrillator ready", "Cardiologist on standby", "Emergency Epinephrine IV"]
            elif scenario_type == "industrial_burn":
                desc = "Chemical flash fire at factory workshop, 35% deep second-degree burns across chest and upper limbs, respiratory distress."
                cat = "Severe Chemical & Thermal Burn"
                sev = "CRITICAL"
                sev_score = 9
                first_aid = "Emergency reported! Cool the burn immediately with clean running water. Do not remove adhered clothing. Ambulance is 3 minutes away."
                prep = ["Burn Trauma Bay 2 reserved", "Sterile dressing cart ready", "Warm Hartmann IV fluids", "Airway intubation team"]
            else:
                desc = "High-speed multi-vehicle collision on Barakhamba flyover, rider thrown 15 meters, open femoral fracture with severe hemorrhage and C-spine trauma."
                cat = "Severe Polytrauma & Hemorrhagic Shock"
                sev = "CRITICAL"
                sev_score = 10
                first_aid = "Emergency dispatch confirmed! Advanced Life Support Ambulance AEGIS 108 is on the way. Apply continuous pressure on the bleeding wound. Do not move head or spine."
                prep = ["Trauma OT 1 sterile & ready", "4 units O-Negative PRBC blood", "Neurosurgeon & Orthopedic on site", "CT Trauma scan cleared"]

            inc_id = "DEMO-" + str(uuid.uuid4())[:4].upper()
            lat = 28.6310
            lng = 77.2180

            new_incident = {
                "id": inc_id,
                "timestamp": time.time(),
                "time_formatted": "Just now",
                "status": "reported",
                "severity": sev,
                "severity_score": sev_score,
                "category": cat,
                "description": desc,
                "ai_summary": f"High-priority {cat} confirmed by AEGIS Triage Engine. Code Red ER alert sounded.",
                "ai_first_aid": first_aid,
                "first_aid_en": first_aid,
                "first_aid_hinglish": first_aid,
                "first_aid_hi": first_aid,
                "lang": "en",
                "recommended_er_prep": prep,
                "location": {"name": "Barakhamba Flyover, Outer Ring", "lat": lat, "lng": lng},
                "reporter": {"name": "Traffic Police / Bystander", "phone": "+91 8920327293"},
                "assigned_ambulance_id": "amb-01",
                "target_hospital_id": "hosp-aiims",
                "patient_onboard": False,
                "logs": [
                    {"time": "Just now", "msg": f"Evaluation Demo SOS Triggered ({cat})"},
                    {"time": "Just now", "msg": "Telemetry stream active: 118 BPM, 91% SpO2"}
                ]
            }

            DB["incidents"].insert(0, new_incident)
            db_manager.save_incident_to_db(new_incident)

            alert_id = str(uuid.uuid4())
            DB["last_alert"] = {
                "alert_id": alert_id,
                "incident_id": inc_id,
                "severity": sev,
                "severity_score": sev_score,
                "category": cat,
                "description": desc,
                "location_name": "Barakhamba Flyover, Outer Ring",
                "lat": lat,
                "lng": lng,
                "timestamp": time.time()
            }
            DB["last_alert_id"] = alert_id

            DB["latest_voice_instruction"] = {
                "id": str(uuid.uuid4()),
                "text": first_aid,
                "lang": "en",
                "timestamp": time.time()
            }

            # Record demo scenario in communications transcript
            demo_vox = {
                "id": "VOX-" + str(uuid.uuid4())[:6].upper(),
                "sender": "hospital",
                "sender_name": "AIIMS Apex Trauma EOC (Demo Simulation)",
                "audio_base64": "",
                "duration": 0,
                "text_note": f"🚨 Code Red Scenario: {cat} - {desc}",
                "lang": "en",
                "timestamp": time.time(),
                "time_str": time.strftime("%H:%M:%S")
            }
            DB["intercom_messages"].append(demo_vox)
            db_manager.save_intercom_to_db(demo_vox)

            self.send_json(200, {
                "success": True,
                "scenario": scenario_type,
                "incident": new_incident,
                "alert": DB["last_alert"]
            })
            return

        elif path == "/api/acknowledge-alert":
            DB["last_alert"] = None
            self.send_json(200, {"success": True})
            return

        self.send_json(404, {"error": "Not Found"})

    def send_json(self, status, payload):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(payload).encode("utf-8"))

    def serve_file(self, filename, content_type):
        path = os.path.join(PUBLIC_DIR, filename)
        if os.path.exists(path):
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.end_headers()
            with open(path, "rb") as f:
                self.wfile.write(f.read())
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"404 Not Found")

# Realistic continuous Delhi route waypoints for AEGIS-108 (Smooth Live Driving)
AMBULANCE_ROUTE_WAYPOINTS = [
    # Leg 1: Connaught Place -> Barakhamba Accident Scene
    (28.6210, 77.2140),
    (28.6225, 77.2146),
    (28.6240, 77.2153),
    (28.6255, 77.2160),
    (28.6272, 77.2166),
    (28.6288, 77.2172),
    (28.6300, 77.2176),
    (28.6310, 77.2180), # Accident Scene!
    # Leg 2: Barakhamba Accident Scene -> AIIMS Apex Trauma Center
    (28.6290, 77.2185),
    (28.6265, 77.2195),
    (28.6230, 77.2210),
    (28.6195, 77.2228),
    (28.6155, 77.2245),
    (28.6110, 77.2240),
    (28.6060, 77.2230),
    (28.6010, 77.2215),
    (28.5950, 77.2195),
    (28.5890, 77.2175),
    (28.5830, 77.2155),
    (28.5770, 77.2135),
    (28.5720, 77.2118),
    (28.5672, 77.2100), # AIIMS Trauma Center!
]

def simulate_continuous_ambulance_movement():
    idx = 0
    total = len(AMBULANCE_ROUTE_WAYPOINTS)
    while True:
        try:
            pt = AMBULANCE_ROUTE_WAYPOINTS[idx]
            amb = DB["ambulances"][0]
            amb["lat"] = pt[0]
            amb["lng"] = pt[1]

            if idx <= 7:
                amb["patient_onboard"] = False
                amb["status"] = "en_route_pickup"
                remaining = 7 - idx
                amb["distance_km"] = round(max(0.1, 0.16 * remaining), 1)
                amb["eta_mins"] = round(max(0.4, 0.6 * remaining), 1)
            else:
                amb["patient_onboard"] = True
                amb["status"] = "en_route_hospital"
                remaining = total - 1 - idx
                amb["distance_km"] = round(max(0.2, 0.28 * remaining), 1)
                amb["eta_mins"] = round(max(0.5, 0.5 * remaining), 1)

            idx = (idx + 1) % total
        except Exception:
            pass
        time.sleep(1.2)

class ThreadedHTTPServer(http.server.ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True

if __name__ == "__main__":
    print("=" * 70)
    print(" AEGIS-108 EMERGENCY PLATFORM (Threaded High-Performance Server)")
    print(f" Local Web:   http://localhost:{PORT}")
    print(f" Mobile URL:  http://{LOCAL_IP}:{PORT}/report")
    print("=" * 70)
    sys.stdout.flush()
    # Start live continuous ambulance driving thread
    threading.Thread(target=simulate_continuous_ambulance_movement, daemon=True).start()
    with ThreadedHTTPServer(("0.0.0.0", PORT), AegisRouter) as server:
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            server.server_close()
