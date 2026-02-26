"""
Timetable seed data parsed from IIIT Pune CSE 2nd Sem timetable.
This is used to auto-populate subjects and timetable entries during setup.
"""

# ---- Subject definitions ----
SUBJECTS = [
    {"name": "Linear Algebra and Differential Equations", "short": "LADE", "is_lab": False},
    {"name": "Digital Logic Design", "short": "DLD", "is_lab": False},
    {"name": "Object Oriented Programming", "short": "OOPs", "is_lab": False},
    {"name": "Consciousness and Values", "short": "CV", "is_lab": False},
    {"name": "Data Structures and Algorithms", "short": "DSA", "is_lab": False},
    {"name": "Entrepreneurship Studies", "short": "Ent Studies", "is_lab": False},
    {"name": "Humanities", "short": "Humanities", "is_lab": False},
    {"name": "DSA Lab", "short": "DSA Lab", "is_lab": True},
    {"name": "OOPs Lab", "short": "OOPs Lab", "is_lab": True},
    {"name": "DLD Lab", "short": "DLD Lab", "is_lab": True},
]

# ---- Theory timetable (same for all groups) ----
THEORY_TIMETABLE = [
    # Monday
    {"short": "LADE",   "day": "mon", "start": "09:30", "end": "10:30", "room": "LH3"},
    {"short": "DLD",    "day": "mon", "start": "10:30", "end": "11:30", "room": "LH3"},
    {"short": "OOPs",   "day": "mon", "start": "11:30", "end": "12:30", "room": "LH3"},
    {"short": "CV",     "day": "mon", "start": "15:30", "end": "16:30", "room": "LH3"},
    # Tuesday
    {"short": "DLD",    "day": "tue", "start": "09:30", "end": "10:30", "room": "LH3"},
    {"short": "LADE",   "day": "tue", "start": "10:30", "end": "11:30", "room": "LH3"},
    {"short": "DSA",    "day": "tue", "start": "11:30", "end": "12:30", "room": "LH3"},
    {"short": "Ent Studies", "day": "tue", "start": "15:30", "end": "16:30", "room": "LH3"},
    # Wednesday
    {"short": "OOPs",       "day": "wed", "start": "09:30", "end": "10:30", "room": "LH3"},
    {"short": "LADE",       "day": "wed", "start": "10:30", "end": "11:30", "room": "LH3"},
    {"short": "Humanities", "day": "wed", "start": "11:30", "end": "12:30", "room": "LH3"},
    # Thursday
    {"short": "DSA",  "day": "thu", "start": "09:30", "end": "10:30", "room": "LH3"},
    {"short": "DLD",  "day": "thu", "start": "10:30", "end": "11:30", "room": "LH3"},
    {"short": "CV",   "day": "thu", "start": "11:30", "end": "12:30", "room": "LH3"},
    # Friday
    {"short": "Humanities", "day": "fri", "start": "09:30", "end": "10:30", "room": "LH3"},
    {"short": "OOPs",      "day": "fri", "start": "10:30", "end": "11:30", "room": "LH3"},
    {"short": "DSA",       "day": "fri", "start": "11:30", "end": "12:30", "room": "LH3"},
]

# ---- Lab timetable per group ----
# Labs run 13:30-15:30 on Mon/Tue/Wed
LAB_TIMETABLE = {
    "G1": [
        {"short": "DSA Lab",  "day": "mon", "start": "13:30", "end": "15:30", "room": "CL1"},
        {"short": "DLD Lab",  "day": "tue", "start": "13:30", "end": "15:30", "room": "EL1"},
        {"short": "OOPs Lab", "day": "wed", "start": "13:30", "end": "15:30", "room": "CL2"},
    ],
    "G2": [
        {"short": "OOPs Lab", "day": "mon", "start": "13:30", "end": "15:30", "room": "CL2"},
        {"short": "DSA Lab",  "day": "tue", "start": "13:30", "end": "15:30", "room": "CL1"},
        {"short": "DLD Lab",  "day": "wed", "start": "13:30", "end": "15:30", "room": "EL1"},
    ],
    "G3": [
        {"short": "DLD Lab",  "day": "mon", "start": "13:30", "end": "15:30", "room": "EL1"},
        {"short": "OOPs Lab", "day": "tue", "start": "13:30", "end": "15:30", "room": "CL2"},
        {"short": "DSA Lab",  "day": "wed", "start": "13:30", "end": "15:30", "room": "CL1"},
    ],
}


def get_full_timetable(lab_group):
    """Return the full timetable (theory + labs) for a given lab group."""
    entries = list(THEORY_TIMETABLE)
    if lab_group in LAB_TIMETABLE:
        entries.extend(LAB_TIMETABLE[lab_group])
    return entries
