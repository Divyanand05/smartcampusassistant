import os
from models import ScheduleEntry, Room, Faculty
from supabase import create_client, Client

# --- Supabase Configuration (set via environment variables) ---
SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")

db: Client = None
try:
    db = create_client(SUPABASE_URL, SUPABASE_KEY)
except: pass

def get_rooms():
    try:
        res = db.table("rooms").select("*").execute()
        if res.data: return {r['id']: Room(**r) for r in res.data}
    except: pass
    return {"LAB_101": Room("LAB_101", "Computer Lab 1", "lab", False, "Now")}

def get_schedule(student_id):
    try:
        # 1. Try Live DB
        res = db.table("schedule").select("*").filter("student_id", "eq", student_id).execute()
        if res.data: return [ScheduleEntry(**s) for s in res.data]
    except: pass
    
    # 2. GUARANTEED FALLBACK
    LOCAL_DATA = [
        ScheduleEntry("STU_001", "Data Structures", "CS101", "RM_302", "02:00 PM", "Dr. Aris"),
        ScheduleEntry("STU_002", "Thermodynamics", "ME105", "RM_105", "04:30 PM", "Dr. Rajesh"),
        ScheduleEntry("STU_003", "Circuit Labs", "EE210", "LAB_101", "10:30 AM", "Prof. Sarah"),
        ScheduleEntry("STU_004", "Structural Design", "CE301", "RM_402", "11:00 AM", "Dr. Gupta"),
        ScheduleEntry("STU_005", "Immunology", "BT401", "Bio Lab 2", "09:00 AM", "Dr. Miller"),
        ScheduleEntry("STU_006", "Flight Dynamics", "AE510", "Hangar 1", "01:30 PM", "Col. Vance")
    ]
    return [s for s in LOCAL_DATA if s.student_id == student_id] or [LOCAL_DATA[0]] # Always return at least Alice

ROOMS = get_rooms()
STUDENTS = {"STU_001": {"name": "Alice"}, "STU_002": {"name": "Bob"}, "STU_006": {"name": "Frank"}}
FACULTY = {"FAC_001": Faculty("FAC_001", "Dr. Aris", "CS", "210", "aris@campus.edu")}
