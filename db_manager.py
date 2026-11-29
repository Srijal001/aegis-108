import sqlite3
import os
import json
import time

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "aegis.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    c = conn.cursor()

    # 1. Incidents Table
    c.execute("""
    CREATE TABLE IF NOT EXISTS incidents (
        id TEXT PRIMARY KEY,
        timestamp REAL,
        time_formatted TEXT,
        status TEXT,
        severity TEXT,
        severity_score INTEGER,
        category TEXT,
        description TEXT,
        ai_summary TEXT,
        ai_first_aid TEXT,
        lang TEXT,
        location_name TEXT,
        lat REAL,
        lng REAL,
        reporter_name TEXT,
        reporter_phone TEXT,
        assigned_ambulance_id TEXT,
        target_hospital_id TEXT,
        patient_onboard INTEGER,
        recommended_er_prep TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # 2. Hospitals Capacity & Resource Registry Table
    c.execute("""
    CREATE TABLE IF NOT EXISTS hospitals (
        id TEXT PRIMARY KEY,
        name TEXT,
        type TEXT,
        lat REAL,
        lng REAL,
        distance_km REAL,
        eta_mins REAL,
        icu_available INTEGER,
        icu_total INTEGER,
        ventilators_free INTEGER,
        blood_o_neg INTEGER,
        match_score INTEGER,
        phone TEXT,
        tag TEXT,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # 3. Ambulance Fleet & Live Telemetry Table
    c.execute("""
    CREATE TABLE IF NOT EXISTS ambulances (
        id TEXT PRIMARY KEY,
        call_sign TEXT,
        type TEXT,
        driver_name TEXT,
        phone TEXT,
        status TEXT,
        lat REAL,
        lng REAL,
        distance_km REAL,
        eta_mins REAL,
        rank TEXT,
        current_incident_id TEXT,
        target_hospital_id TEXT,
        patient_onboard INTEGER,
        vitals_hr INTEGER,
        vitals_spo2 INTEGER,
        vitals_bp TEXT,
        vitals_resp INTEGER,
        vitals_ecg TEXT,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # 4. Clinical Audit Trail & Event Logs Table
    c.execute("""
    CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        incident_id TEXT,
        event_type TEXT,
        details TEXT,
        timestamp REAL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # 5. 2-Way Intercom Voice Transcripts Table
    c.execute("""
    CREATE TABLE IF NOT EXISTS intercom_messages (
        id TEXT PRIMARY KEY,
        sender TEXT,
        sender_name TEXT,
        duration REAL,
        text_note TEXT,
        lang TEXT,
        timestamp REAL,
        time_str TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()

def log_audit_event(incident_id, event_type, details):
    try:
        conn = get_connection()
        c = conn.cursor()
        c.execute("""
        INSERT INTO audit_logs (incident_id, event_type, details, timestamp)
        VALUES (?, ?, ?, ?)
        """, (incident_id, event_type, details, time.time()))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error logging audit: {e}")

def save_incident_to_db(inc):
    try:
        conn = get_connection()
        c = conn.cursor()
        prep_json = json.dumps(inc.get("recommended_er_prep", []))
        c.execute("""
        INSERT OR REPLACE INTO incidents (
            id, timestamp, time_formatted, status, severity, severity_score, category,
            description, ai_summary, ai_first_aid, lang, location_name, lat, lng,
            reporter_name, reporter_phone, assigned_ambulance_id, target_hospital_id,
            patient_onboard, recommended_er_prep
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            inc.get("id"), inc.get("timestamp"), inc.get("time_formatted", "Just now"),
            inc.get("status", "reported"), inc.get("severity", "CRITICAL"),
            inc.get("severity_score", 9), inc.get("category", "Emergency Trauma"),
            inc.get("description", ""), inc.get("ai_summary", ""), inc.get("ai_first_aid", ""),
            inc.get("lang", "en"), inc.get("location", {}).get("name", "New Delhi"),
            inc.get("location", {}).get("lat", 28.6310), inc.get("location", {}).get("lng", 77.2180),
            inc.get("reporter", {}).get("name", "Bystander Phone"), inc.get("reporter", {}).get("phone", "+91 8920327293"),
            inc.get("assigned_ambulance_id", "amb-01"), inc.get("target_hospital_id", "hosp-aiims"),
            1 if inc.get("patient_onboard") else 0, prep_json
        ))
        conn.commit()
        conn.close()
        log_audit_event(inc.get("id"), "SOS_TRIGGERED", f"Emergency reported: {inc.get('category')}")
    except Exception as e:
        print(f"Error saving incident: {e}")

def save_intercom_to_db(msg):
    try:
        conn = get_connection()
        c = conn.cursor()
        c.execute("""
        INSERT OR REPLACE INTO intercom_messages (
            id, sender, sender_name, duration, text_note, lang, timestamp, time_str
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            msg.get("id"), msg.get("sender"), msg.get("sender_name"),
            msg.get("duration", 0), msg.get("text_note", ""), msg.get("lang", "en"),
            msg.get("timestamp", time.time()), msg.get("time_str", "")
        ))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error saving intercom: {e}")

def update_ambulance_telemetry_in_db(amb):
    try:
        conn = get_connection()
        c = conn.cursor()
        vitals = amb.get("vitals", {})
        c.execute("""
        INSERT OR REPLACE INTO ambulances (
            id, call_sign, type, driver_name, phone, status, lat, lng,
            distance_km, eta_mins, rank, current_incident_id, target_hospital_id,
            patient_onboard, vitals_hr, vitals_spo2, vitals_bp, vitals_resp, vitals_ecg
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            amb.get("id"), amb.get("call_sign"), amb.get("type"), amb.get("driver_name"),
            amb.get("phone"), amb.get("status"), amb.get("lat"), amb.get("lng"),
            amb.get("distance_km"), amb.get("eta_mins"), amb.get("rank"),
            amb.get("current_incident_id"), amb.get("target_hospital_id"),
            1 if amb.get("patient_onboard") else 0,
            vitals.get("hr", 118), vitals.get("spo2", 92), vitals.get("bp", "95/60"),
            vitals.get("resp", 24), vitals.get("ecg", "Sinus Tachycardia")
        ))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error saving ambulance: {e}")

def sync_hospitals_to_db(hospitals):
    try:
        conn = get_connection()
        c = conn.cursor()
        for h in hospitals:
            c.execute("""
            INSERT OR REPLACE INTO hospitals (
                id, name, type, lat, lng, distance_km, eta_mins,
                icu_available, icu_total, ventilators_free, blood_o_neg, match_score, phone, tag
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                h["id"], h["name"], h["type"], h["lat"], h["lng"], h["distance_km"],
                h["eta_mins"], h["icu_available"], h["icu_total"], h["ventilators_free"],
                h["blood_o_neg"], h["match_score"], h["phone"], h["tag"]
            ))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error syncing hospitals: {e}")

def get_db_stats():
    try:
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM incidents")
        total_incidents = c.fetchone()[0]

        c.execute("SELECT COUNT(*) FROM audit_logs")
        total_logs = c.fetchone()[0]

        c.execute("SELECT COUNT(*) FROM intercom_messages")
        total_intercom = c.fetchone()[0]

        c.execute("SELECT SUM(icu_available) FROM hospitals")
        total_icu = c.fetchone()[0] or 17

        db_size_bytes = os.path.getsize(DB_PATH) if os.path.exists(DB_PATH) else 0

        conn.close()
        return {
            "status": "connected",
            "engine": "SQLite3 (ACID Compliant)",
            "database_file": "aegis.db",
            "size_kb": round(db_size_bytes / 1024, 2),
            "total_incidents": total_incidents,
            "total_audit_events": total_logs,
            "total_intercom_records": total_intercom,
            "available_icu_beds": total_icu,
            "last_synced": time.strftime("%Y-%m-%d %H:%M:%S")
        }
    except Exception as e:
        return {"status": "error", "error": str(e)}

def export_all_records():
    try:
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT * FROM incidents ORDER BY timestamp DESC LIMIT 50")
        incidents = [dict(row) for row in c.fetchall()]

        c.execute("SELECT * FROM audit_logs ORDER BY timestamp DESC LIMIT 100")
        logs = [dict(row) for row in c.fetchall()]

        c.execute("SELECT * FROM intercom_messages ORDER BY timestamp DESC LIMIT 50")
        intercom = [dict(row) for row in c.fetchall()]

        conn.close()
        return {
            "system": "AEGIS-108 Clinical Emergency Database",
            "export_time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "compliance": "HL7 / FHIR Data Ready",
            "records": {
                "incidents": incidents,
                "audit_trail": logs,
                "intercom_transcripts": intercom
            }
        }
    except Exception as e:
        return {"error": str(e)}
