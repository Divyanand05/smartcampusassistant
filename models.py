from dataclasses import dataclass
from typing import List, Optional

@dataclass
class ScheduleEntry:
    student_id: str
    subject: str
    code: str
    room: str
    time: str
    faculty: str

@dataclass
class Room:
    id: str
    name: str
    type: str
    occupied: bool
    next_free: str

@dataclass
class Faculty:
    id: str
    name: str
    dept: str
    office: str
    email: str
