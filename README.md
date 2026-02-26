# ☂️ Umbrella — Real-Time Student Attendance Tracker

A web application that helps college students track their attendance in real-time, automatically calculates whether they can safely skip classes, and provides a calendar-based interface for marking attendance day-by-day.

Built specifically with **IIIT Pune CSE 2nd Semester** timetable data pre-loaded, but designed to be general-purpose for any student.

---

## ✨ Features

- **Auto-Parsed Timetable** — Subjects and weekly schedule are pre-configured from the IIIT Pune CSE 2nd Sem timetable. No manual entry needed.
- **Setup Wizard** — New users enter their semester start date, lab group (G1/G2/G3), and desired attendance benchmark (default 80%).
- **Auto-Generated Attendance Records** — The app generates all class dates from your semester start to today, so you can fill in past attendance at your own pace.
- **Calendar View** — Monthly calendar with color-coded dots (green = present, red = absent, grey = unmarked) for each class.
- **Day View** — Click any day to see all classes scheduled, mark each one present/absent individually or use bulk mark.
- **Skip Calculator** — For every subject, see:
  - Can you skip the next class and stay above your benchmark?
  - How many consecutive classes you can skip safely
  - How many classes you need to attend to recover if you're below benchmark
- **Real-Time Dashboard** — Overall attendance percentage, subjects at risk, today's schedule with quick-mark buttons, and per-subject cards.
- **Per-Subject Benchmark** — Set different attendance targets for different subjects.
- **Attendance History** — Filterable log of all marked attendance records.
- **File Upload** — Upload timetable photos/PDFs for personal reference.
- **Multi-User** — Each user has their own independent setup, timetable, and attendance data.

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| Backend | Python 3, Flask 3.0 |
| Database | SQLite (via Flask-SQLAlchemy) |
| Auth | Flask-Login (session-based) |
| CSRF Protection | Flask-WTF |
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Templating | Jinja2 |

---

## 📁 Project Structure

```
legendary-umbrella/
├── app.py                  # App factory & entry point
├── gui.py                  # Desktop GUI launcher (native window)
├── config.py               # Configuration (DB, uploads, benchmark)
├── models.py               # Database models (User, Subject, Timetable, Attendance, Upload)
├── auth.py                 # Authentication routes (register, login, logout)
├── routes.py               # Main app routes & API endpoints
├── timetable_data.py       # Pre-parsed timetable seed data
├── requirements.txt        # Python dependencies
├── Umbrella.spec           # PyInstaller build spec (for .exe)
├── README.md               # This file
│
├── templates/
│   ├── base.html           # Base layout (navbar, flash messages)
│   ├── login.html          # Login page
│   ├── register.html       # Registration page
│   ├── setup.html          # Setup wizard (semester start, lab group, benchmark)
│   ├── dashboard.html      # Main dashboard with stats & today's classes
│   ├── subjects.html       # Subject list with attendance & benchmark editing
│   ├── timetable.html      # Weekly timetable grid (Mon–Fri)
│   ├── calendar.html       # Monthly calendar with attendance dots
│   ├── day_view.html       # Single-day detail with mark present/absent buttons
│   ├── attendance.html     # Attendance history log with filters
│   └── upload.html         # Upload timetable images/PDFs
│
├── static/
│   ├── css/style.css       # All styles
│   ├── js/main.js          # Client-side JS (AJAX, nav toggle, etc.)
│   └── uploads/            # User-uploaded files (created at runtime)
│
├── instance/
│   └── attendance.db       # SQLite database (created at runtime)
│
└── .vscode/
    └── settings.json       # VS Code Jinja-HTML support
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.10+** installed and available on your PATH
- **pip** (comes with Python)
- A modern web browser

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/legendary-umbrella.git
cd legendary-umbrella
```

### 2. Create a Virtual Environment (Recommended)

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:

| Package | Purpose |
|---------|---------|
| Flask 3.0.0 | Web framework |
| Flask-SQLAlchemy 3.1.1 | Database ORM |
| Flask-Login 0.6.3 | User session management |
| Flask-WTF 1.2.1 | CSRF protection |
| Werkzeug 3.0.1 | WSGI utilities |
| WTForms 3.1.1 | Form handling |
| email-validator 2.1.0 | Email validation |
| flaskwebgui 1.1.9 | Desktop GUI window |
| PyInstaller 6.19.0 | Build standalone .exe (optional) |

### 4. Run the Application

You have **two ways** to run Umbrella:

#### Option A: Desktop GUI (Recommended)

```bash
python gui.py
```

This opens Umbrella in a **native desktop window** — no browser tabs, feels like a real app. Uses your system's Chrome/Edge engine.

#### Option B: Browser Mode

```bash
python app.py
```

This starts a regular Flask server on **http://127.0.0.1:5000** — open it in any browser.

#### Option C: Standalone Executable (No Python Required)

If you have the pre-built `.exe`, just double-click it:

```
dist\Umbrella\Umbrella.exe
```

This launches the desktop GUI window — **no Python installation needed**. The database and uploads folder are created next to the `.exe` automatically.

> The SQLite database and upload directory are created automatically on first run (next to the exe or in the project folder).

---

### 🔨 Building the Executable

To build the standalone `.exe` yourself:

1. **Install PyInstaller** (if not already):

   ```bash
   pip install pyinstaller
   ```

2. **Build using the spec file**:

   ```bash
   pyinstaller Umbrella.spec --noconfirm
   ```

3. **Output** is at `dist\Umbrella\Umbrella.exe` (~10 MB). The full bundle is in `dist\Umbrella\` — distribute the entire folder.

4. **Run**:

   ```bash
   dist\Umbrella\Umbrella.exe
   ```

> **Note:** The `.exe` bundles all Python dependencies, templates, and static files. The SQLite database and uploads folder are created next to the executable at runtime.

---

## 📖 How to Use

### Step 1: Register & Login

1. Open http://127.0.0.1:5000 in your browser.
2. Click **Register** and create an account (username, email, password).
3. Log in with your credentials.

### Step 2: Complete the Setup Wizard

On first login, you'll be guided through the setup:

1. **Semester Start Date** — Enter the date your semester began (e.g., `2025-01-13`). The app will generate class records from this date to today.
2. **Lab Group** — Select your lab group:
   - **G1** — MIS ending in 01–20 (DSA Lab Mon, DLD Lab Tue, OOPs Lab Wed)
   - **G2** — MIS ending in 21–40 (OOPs Lab Mon, DSA Lab Tue, DLD Lab Wed)
   - **G3** — MIS ending in 41–60 (DLD Lab Mon, OOPs Lab Tue, DSA Lab Wed)
3. **Attendance Benchmark** — Set your target percentage (default: 80%).

The app will automatically:
- Create all 10 subjects (7 theory + 3 labs)
- Populate your weekly timetable
- Generate attendance records for every class from semester start to today (all initially "unmarked")

### Step 3: Mark Your Attendance

You have multiple ways to mark attendance:

#### Via Dashboard
- Today's classes appear at the top with **Present** / **Absent** buttons.

#### Via Calendar
- Navigate to **Calendar** in the navbar.
- Each day shows colored dots: 🟢 present, 🔴 absent, ⚫ unmarked.
- Click any day to open the **Day View**.

#### Via Day View
- See all classes for that day with times and rooms.
- Mark each class individually, or use **Mark All Present** / **Mark All Absent** for bulk actions.

### Step 4: Monitor Your Attendance

#### Dashboard
- **Overall attendance %** across all subjects
- **Subjects at risk** count (below benchmark)
- **Unmarked classes** reminder
- Per-subject cards showing: attendance %, skip eligibility, recovery info

#### Subjects Page
- Detailed per-subject breakdown: present, absent, unmarked, and total counts
- Edit the benchmark for individual subjects
- Skip calculator for each subject

#### Attendance History
- Filter by subject
- See a chronological log of all marked records

### Step 5: Upload Timetable Reference (Optional)

- Go to **Upload** to save a photo or PDF of your physical timetable for reference.
- Supported formats: PNG, JPG, GIF, PDF (max 16 MB).

---

## 🔌 API Endpoints

The app includes JSON API endpoints for AJAX interactions:

| Endpoint | Method | Body | Description |
|----------|--------|------|-------------|
| `/api/mark` | POST | `{ "subject_id": 1, "date": "2025-02-10", "status": "present" }` | Mark a single class. Returns updated subject stats. |
| `/api/mark-bulk` | POST | `{ "date": "2025-02-10", "status": "present" }` | Mark all unmarked classes on a date. Returns count updated. |
| `/api/stats` | GET | — | Returns JSON array of all subjects with full stats. |

All API endpoints require authentication (session cookie) and CSRF token (`X-CSRFToken` header).

---

## ⚙️ Configuration

Configuration is in `config.py`. Key settings:

| Setting | Default | Description |
|---------|---------|-------------|
| `SECRET_KEY` | `"dev-secret-key-change-in-production"` | Flask session secret. **Change this in production!** |
| `SQLALCHEMY_DATABASE_URI` | `sqlite:///instance/attendance.db` | Database path. Override with `DATABASE_URL` env var. |
| `UPLOAD_FOLDER` | `static/uploads` | Where uploaded files are stored. |
| `MAX_CONTENT_LENGTH` | 16 MB | Maximum upload file size. |
| `DEFAULT_BENCHMARK` | 80 | Default attendance benchmark percentage. |

### Environment Variables

| Variable | Purpose |
|----------|---------|
| `SECRET_KEY` | Override the default secret key |
| `DATABASE_URL` | Override the default SQLite database path |

---

## 🎓 Pre-Loaded Timetable

The timetable in `timetable_data.py` is based on **IIIT Pune CSE 2nd Semester**:

### Theory Subjects
| # | Subject | Short Name |
|---|---------|------------|
| 1 | Linear Algebra and Differential Equations | LADE |
| 2 | Digital Logic Design | DLD |
| 3 | Object Oriented Programming | OOPs |
| 4 | Consciousness and Values | CV |
| 5 | Data Structures and Algorithms | DSA |
| 6 | Entrepreneurship Studies | Ent Studies |
| 7 | Humanities | Humanities |

### Lab Subjects
| # | Subject | Short Name |
|---|---------|------------|
| 8 | DSA Lab | DSA Lab |
| 9 | OOPs Lab | OOPs Lab |
| 10 | DLD Lab | DLD Lab |

### Weekly Schedule (Theory — All Groups)

| Time | Monday | Tuesday | Wednesday | Thursday | Friday |
|------|--------|---------|-----------|----------|--------|
| 09:30–10:30 | LADE | DLD | OOPs | DSA | Humanities |
| 10:30–11:30 | DLD | LADE | LADE | DLD | OOPs |
| 11:30–12:30 | OOPs | DSA | Humanities | CV | DSA |
| 15:30–16:30 | CV | Ent Studies | — | — | — |

### Lab Schedule (13:30–15:30)

| Group | Monday | Tuesday | Wednesday |
|-------|--------|---------|-----------|
| G1 | DSA Lab (CL1) | DLD Lab (EL1) | OOPs Lab (CL2) |
| G2 | OOPs Lab (CL2) | DSA Lab (CL1) | DLD Lab (EL1) |
| G3 | DLD Lab (EL1) | OOPs Lab (CL2) | DSA Lab (CL1) |

### Customizing for a Different Timetable

To use this app for a different semester or college:

1. Open `timetable_data.py`
2. Edit the `SUBJECTS` list — add/remove subjects with `name`, `short` name, and `is_lab` flag
3. Edit `THEORY_TIMETABLE` — define theory class slots with `short`, `day`, `start`, `end`, `room`
4. Edit `LAB_TIMETABLE` — define lab slots per group (or remove if not applicable)
5. Delete the `instance/` folder to reset the database
6. Re-run the app — existing users will need to go through setup again

---

## 🧠 How the Skip Calculator Works

The app uses a simple formula based on your **marked** classes (excludes unmarked):

- **Attendance %** = `(classes attended / total marked classes) × 100`
- **Can Skip?** — If skipping 1 more class still keeps you ≥ benchmark → Yes
- **Classes Can Skip** — Counts how many consecutive absences before dropping below benchmark
- **Classes to Recover** — If below benchmark, counts how many consecutive present classes to reach benchmark again

> "Unmarked" classes are not counted in calculations. They exist as placeholders for you to fill in.

---

## 🔄 Re-Running Setup

If you need to change your semester start date, lab group, or reset all data:

1. Click the ⚙️ icon next to your username in the navbar
2. Or navigate to `/setup`
3. Submit the form — **this will clear all your existing subjects, timetable, and attendance records** and regenerate from scratch

---

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| `sqlite3.OperationalError: unable to open database file` | The `instance/` directory doesn't exist. The app creates it automatically, but if it fails, manually create `mkdir instance` in the project root. |
| CSRF token errors on forms | Make sure cookies are enabled. Try clearing browser cookies and logging in again. |
| Templates show red squiggles in VS Code | Install the **"Better Jinja"** extension and use the included `.vscode/settings.json` which maps `*.html` to `jinja-html`. |
| Port 5000 already in use | Change the port in `app.py`: `app.run(debug=True, port=5001)` |
| Want to reset all data | Delete the `instance/` folder and restart the app. |

---

## 📄 License

See [LICENSE](LICENSE) for details.
