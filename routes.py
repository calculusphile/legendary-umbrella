import os
from datetime import date, datetime, timedelta
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app, jsonify
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from models import (
    db, Subject, TimetableEntry, AttendanceRecord, UploadedFile,
    DAYS_OF_WEEK, DAY_CODE_TO_WEEKDAY, WEEKDAY_TO_CODE, DAY_NAMES,
)
from timetable_data import SUBJECTS, get_full_timetable

main_bp = Blueprint("main", __name__)


def allowed_file(filename):
    return "." in filename and \
        filename.rsplit(".", 1)[1].lower() in current_app.config["ALLOWED_EXTENSIONS"]


def get_today_day_code():
    wd = date.today().weekday()
    return WEEKDAY_TO_CODE.get(wd, "mon")


def generate_class_dates(user):
    """Generate all class dates from semester_start to today based on timetable,
    and create unmarked attendance records for any that don't exist yet."""
    if not user.semester_start:
        return

    today = date.today()
    entries = TimetableEntry.query.filter_by(user_id=user.id).all()
    if not entries:
        return

    # Group entries by weekday number
    entries_by_weekday = {}
    for entry in entries:
        wd = DAY_CODE_TO_WEEKDAY.get(entry.day_of_week)
        if wd is not None:
            entries_by_weekday.setdefault(wd, []).append(entry)

    # Get existing records to avoid duplicates
    existing = set()
    records = AttendanceRecord.query.filter_by(user_id=user.id).all()
    for r in records:
        existing.add((r.subject_id, r.date))

    # Iterate from semester start to today
    current = user.semester_start
    new_records = []
    while current <= today:
        wd = current.weekday()
        if wd in entries_by_weekday:
            for entry in entries_by_weekday[wd]:
                key = (entry.subject_id, current)
                if key not in existing:
                    new_records.append(AttendanceRecord(
                        user_id=user.id,
                        subject_id=entry.subject_id,
                        date=current,
                        status="unmarked",
                    ))
                    existing.add(key)
        current += timedelta(days=1)

    if new_records:
        db.session.bulk_save_objects(new_records)
        db.session.commit()


# ---- Setup Wizard ----

@main_bp.route("/setup", methods=["GET", "POST"])
@login_required
def setup():
    if request.method == "POST":
        semester_start = request.form.get("semester_start")
        lab_group = request.form.get("lab_group")
        benchmark = request.form.get("benchmark", 80, type=float)

        if not semester_start:
            flash("Please enter your semester start date.", "danger")
            return render_template("setup.html")

        try:
            start_date = datetime.strptime(semester_start, "%Y-%m-%d").date()
        except ValueError:
            flash("Invalid date format.", "danger")
            return render_template("setup.html")

        if not lab_group or lab_group not in ("G1", "G2", "G3"):
            flash("Please select your lab group.", "danger")
            return render_template("setup.html")

        # Save user settings
        current_user.semester_start = start_date
        current_user.lab_group = lab_group
        current_user.setup_complete = True

        # Clear old data if re-setup
        TimetableEntry.query.filter_by(user_id=current_user.id).delete()
        AttendanceRecord.query.filter_by(user_id=current_user.id).delete()
        Subject.query.filter_by(user_id=current_user.id).delete()
        db.session.flush()

        # Create subjects
        subject_map = {}
        for s_data in SUBJECTS:
            subj = Subject(
                user_id=current_user.id,
                name=s_data["name"],
                short_name=s_data["short"],
                is_lab=s_data["is_lab"],
                benchmark=benchmark,
            )
            db.session.add(subj)
            db.session.flush()
            subject_map[s_data["short"]] = subj

        # Create timetable entries
        full_tt = get_full_timetable(lab_group)
        for entry_data in full_tt:
            subj = subject_map.get(entry_data["short"])
            if subj:
                entry = TimetableEntry(
                    user_id=current_user.id,
                    subject_id=subj.id,
                    day_of_week=entry_data["day"],
                    start_time=entry_data["start"],
                    end_time=entry_data["end"],
                    room=entry_data.get("room"),
                )
                db.session.add(entry)

        db.session.commit()

        # Generate attendance records from semester start to today
        generate_class_dates(current_user)

        flash("Setup complete! Your timetable and attendance records have been generated.", "success")
        return redirect(url_for("main.dashboard"))

    return render_template("setup.html")


# ---- Dashboard ----

@main_bp.route("/")
@main_bp.route("/dashboard")
@login_required
def dashboard():
    if not current_user.setup_complete:
        return redirect(url_for("main.setup"))

    # Ensure records are up-to-date
    generate_class_dates(current_user)

    subjects = Subject.query.filter_by(user_id=current_user.id).all()
    today_code = get_today_day_code()

    today_entries = TimetableEntry.query.filter_by(
        user_id=current_user.id, day_of_week=today_code
    ).order_by(TimetableEntry.start_time).all()

    today_records = AttendanceRecord.query.filter_by(
        user_id=current_user.id, date=date.today()
    ).all()
    today_status_map = {r.subject_id: r for r in today_records}

    # Stats
    total_subjects = len([s for s in subjects if not s.is_lab])
    total_labs = len([s for s in subjects if s.is_lab])
    all_attended = sum(s.attended_classes for s in subjects)
    all_marked = sum(s.marked_total for s in subjects)
    overall_pct = round((all_attended / all_marked * 100), 1) if all_marked > 0 else 100
    subjects_at_risk = sum(1 for s in subjects if s.status == "danger" and s.marked_total > 0)
    total_unmarked = sum(s.unmarked_classes for s in subjects)

    return render_template(
        "dashboard.html",
        subjects=subjects,
        today_entries=today_entries,
        today_status_map=today_status_map,
        today_day=DAY_NAMES.get(today_code, "Today"),
        today_date=date.today(),
        total_subjects=total_subjects,
        total_labs=total_labs,
        all_attended=all_attended,
        all_marked=all_marked,
        overall_pct=overall_pct,
        subjects_at_risk=subjects_at_risk,
        total_unmarked=total_unmarked,
        semester_start=current_user.semester_start,
    )


# ---- Subjects ----

@main_bp.route("/subjects")
@login_required
def subjects():
    if not current_user.setup_complete:
        return redirect(url_for("main.setup"))
    subjects = Subject.query.filter_by(user_id=current_user.id).order_by(Subject.is_lab, Subject.name).all()
    return render_template("subjects.html", subjects=subjects)


@main_bp.route("/subjects/<int:subject_id>/edit", methods=["POST"])
@login_required
def edit_subject(subject_id):
    subject = Subject.query.filter_by(id=subject_id, user_id=current_user.id).first_or_404()
    benchmark = request.form.get("benchmark", subject.benchmark, type=float)
    subject.benchmark = max(0, min(100, benchmark))
    db.session.commit()
    flash(f"Benchmark for {subject.name} updated to {subject.benchmark}%.", "success")
    return redirect(url_for("main.subjects"))


# ---- Timetable View ----

@main_bp.route("/timetable")
@login_required
def timetable():
    if not current_user.setup_complete:
        return redirect(url_for("main.setup"))

    entries = TimetableEntry.query.filter_by(user_id=current_user.id).order_by(TimetableEntry.start_time).all()
    timetable_by_day = {}
    for day_code, day_name in DAYS_OF_WEEK[:5]:  # Mon-Fri only
        timetable_by_day[day_code] = {
            "name": day_name,
            "entries": [e for e in entries if e.day_of_week == day_code]
        }

    return render_template("timetable.html", timetable_by_day=timetable_by_day, days=DAYS_OF_WEEK[:5])


# ---- Calendar Attendance ----

@main_bp.route("/calendar")
@main_bp.route("/calendar/<int:year>/<int:month>")
@login_required
def calendar_view(year=None, month=None):
    if not current_user.setup_complete:
        return redirect(url_for("main.setup"))

    generate_class_dates(current_user)

    today = date.today()
    if year is None:
        year = today.year
    if month is None:
        month = today.month

    # Calculate month boundaries
    first_day = date(year, month, 1)
    if month == 12:
        last_day = date(year + 1, 1, 1) - timedelta(days=1)
    else:
        last_day = date(year, month + 1, 1) - timedelta(days=1)

    # Previous and next month
    if month == 1:
        prev_year, prev_month = year - 1, 12
    else:
        prev_year, prev_month = year, month - 1
    if month == 12:
        next_year, next_month = year + 1, 1
    else:
        next_year, next_month = year, month + 1

    # Get all attendance records for this month
    records = AttendanceRecord.query.filter(
        AttendanceRecord.user_id == current_user.id,
        AttendanceRecord.date >= first_day,
        AttendanceRecord.date <= last_day,
    ).order_by(AttendanceRecord.date).all()

    # Group by date
    records_by_date = {}
    for r in records:
        records_by_date.setdefault(r.date, []).append(r)

    # Subject map
    subjects = Subject.query.filter_by(user_id=current_user.id).all()
    subject_map = {s.id: s for s in subjects}

    # Build calendar weeks (list of lists of day-data)
    import calendar as cal
    cal_obj = cal.Calendar(firstweekday=0)  # Monday first
    weeks = []
    for week in cal_obj.monthdatescalendar(year, month):
        week_data = []
        for day in week:
            day_data = {
                "date": day,
                "in_month": day.month == month,
                "is_today": day == today,
                "records": records_by_date.get(day, []),
                "is_weekend": day.weekday() >= 5,
            }
            week_data.append(day_data)
        weeks.append(week_data)

    month_name = first_day.strftime("%B %Y")

    return render_template(
        "calendar.html",
        weeks=weeks,
        month_name=month_name,
        year=year,
        month=month,
        prev_year=prev_year,
        prev_month=prev_month,
        next_year=next_year,
        next_month=next_month,
        subject_map=subject_map,
        today=today,
        semester_start=current_user.semester_start,
    )


@main_bp.route("/calendar/day/<string:date_str>")
@login_required
def calendar_day(date_str):
    """Get detailed view of a specific day's classes."""
    if not current_user.setup_complete:
        return redirect(url_for("main.setup"))

    try:
        day = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        flash("Invalid date.", "danger")
        return redirect(url_for("main.calendar_view"))

    records = AttendanceRecord.query.filter_by(
        user_id=current_user.id, date=day
    ).all()

    subjects = Subject.query.filter_by(user_id=current_user.id).all()
    subject_map = {s.id: s for s in subjects}

    # Get timetable entries for this day
    day_code = WEEKDAY_TO_CODE.get(day.weekday())
    timetable_entries = TimetableEntry.query.filter_by(
        user_id=current_user.id, day_of_week=day_code
    ).order_by(TimetableEntry.start_time).all() if day_code else []

    # Map records by subject
    record_by_subject = {r.subject_id: r for r in records}

    return render_template(
        "day_view.html",
        day=day,
        day_name=DAY_NAMES.get(day_code, ""),
        records=records,
        timetable_entries=timetable_entries,
        record_by_subject=record_by_subject,
        subject_map=subject_map,
    )


# ---- Mark Attendance ----

@main_bp.route("/attendance/mark", methods=["POST"])
@login_required
def mark_attendance():
    subject_id = request.form.get("subject_id", type=int)
    status = request.form.get("status")  # present, absent
    record_date = request.form.get("date", date.today().isoformat())

    try:
        record_date = datetime.strptime(record_date, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        record_date = date.today()

    if not subject_id or status not in ("present", "absent"):
        flash("Invalid attendance data.", "danger")
        return redirect(request.form.get("next") or url_for("main.dashboard"))

    subject = Subject.query.filter_by(id=subject_id, user_id=current_user.id).first()
    if not subject:
        flash("Invalid subject.", "danger")
        return redirect(request.form.get("next") or url_for("main.dashboard"))

    # Find or create record
    record = AttendanceRecord.query.filter_by(
        user_id=current_user.id, subject_id=subject_id, date=record_date
    ).first()

    if record:
        record.status = status
    else:
        record = AttendanceRecord(
            user_id=current_user.id,
            subject_id=subject_id,
            date=record_date,
            status=status,
        )
        db.session.add(record)

    db.session.commit()

    status_text = "Present" if status == "present" else "Absent"
    flash(f"Marked {status_text} for {subject.short_name or subject.name}.", "success")

    next_url = request.form.get("next") or url_for("main.dashboard")
    return redirect(next_url)


@main_bp.route("/attendance/mark-bulk", methods=["POST"])
@login_required
def mark_attendance_bulk():
    """Mark all classes on a date as present or absent at once."""
    record_date = request.form.get("date")
    status = request.form.get("status")  # present, absent

    try:
        record_date = datetime.strptime(record_date, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        flash("Invalid date.", "danger")
        return redirect(request.form.get("next") or url_for("main.calendar_view"))

    if status not in ("present", "absent"):
        flash("Invalid status.", "danger")
        return redirect(request.form.get("next") or url_for("main.calendar_view"))

    records = AttendanceRecord.query.filter_by(
        user_id=current_user.id, date=record_date
    ).all()

    for r in records:
        if r.status == "unmarked":
            r.status = status

    db.session.commit()
    flash(f"All classes on {record_date.strftime('%b %d')} marked as {status}.", "success")
    return redirect(request.form.get("next") or url_for("main.calendar_day", date_str=record_date.isoformat()))


# ---- Attendance History ----

@main_bp.route("/attendance")
@login_required
def attendance():
    if not current_user.setup_complete:
        return redirect(url_for("main.setup"))

    subjects = Subject.query.filter_by(user_id=current_user.id).order_by(Subject.name).all()

    filter_subject = request.args.get("subject_id", type=int)
    query = AttendanceRecord.query.filter_by(user_id=current_user.id)
    if filter_subject:
        query = query.filter_by(subject_id=filter_subject)
    query = query.filter(AttendanceRecord.status != "unmarked")
    history = query.order_by(AttendanceRecord.date.desc()).limit(100).all()

    subject_map = {s.id: s for s in subjects}

    return render_template(
        "attendance.html",
        subjects=subjects,
        history=history,
        subject_map=subject_map,
        filter_subject=filter_subject,
    )


@main_bp.route("/attendance/<int:record_id>/delete", methods=["POST"])
@login_required
def delete_attendance(record_id):
    record = AttendanceRecord.query.filter_by(id=record_id, user_id=current_user.id).first_or_404()
    record.status = "unmarked"
    db.session.commit()
    flash("Attendance record reset.", "info")
    return redirect(request.form.get("next") or url_for("main.attendance"))


# ---- Upload Timetable ----

@main_bp.route("/upload", methods=["GET", "POST"])
@login_required
def upload_timetable():
    if request.method == "POST":
        if "file" not in request.files:
            flash("No file selected.", "danger")
            return redirect(url_for("main.upload_timetable"))

        file = request.files["file"]
        if file.filename == "":
            flash("No file selected.", "danger")
            return redirect(url_for("main.upload_timetable"))

        if file and allowed_file(file.filename):
            original_name = file.filename
            filename = secure_filename(
                f"{current_user.id}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{original_name}"
            )
            upload_dir = current_app.config["UPLOAD_FOLDER"]
            os.makedirs(upload_dir, exist_ok=True)
            file.save(os.path.join(upload_dir, filename))

            record = UploadedFile(
                user_id=current_user.id,
                filename=filename,
                original_filename=original_name
            )
            db.session.add(record)
            db.session.commit()
            flash(f"'{original_name}' uploaded successfully!", "success")
            return redirect(url_for("main.upload_timetable"))
        else:
            flash("File type not allowed. Use PNG, JPG, or PDF.", "danger")

    files = UploadedFile.query.filter_by(user_id=current_user.id) \
        .order_by(UploadedFile.upload_date.desc()).all()
    return render_template("upload.html", uploaded_files=files)


@main_bp.route("/upload/<int:file_id>/delete", methods=["POST"])
@login_required
def delete_upload(file_id):
    upload = UploadedFile.query.filter_by(id=file_id, user_id=current_user.id).first_or_404()
    filepath = os.path.join(current_app.config["UPLOAD_FOLDER"], upload.filename)
    if os.path.exists(filepath):
        os.remove(filepath)
    db.session.delete(upload)
    db.session.commit()
    flash("File deleted.", "info")
    return redirect(url_for("main.upload_timetable"))


# ---- API endpoints for AJAX ----

@main_bp.route("/api/mark", methods=["POST"])
@login_required
def api_mark():
    """AJAX endpoint to mark attendance without page reload."""
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data"}), 400

    subject_id = data.get("subject_id")
    status = data.get("status")
    record_date = data.get("date")

    try:
        record_date = datetime.strptime(record_date, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return jsonify({"error": "Invalid date"}), 400

    if not subject_id or status not in ("present", "absent"):
        return jsonify({"error": "Invalid data"}), 400

    subject = Subject.query.filter_by(id=subject_id, user_id=current_user.id).first()
    if not subject:
        return jsonify({"error": "Subject not found"}), 404

    record = AttendanceRecord.query.filter_by(
        user_id=current_user.id, subject_id=subject_id, date=record_date
    ).first()

    if record:
        record.status = status
    else:
        record = AttendanceRecord(
            user_id=current_user.id, subject_id=subject_id,
            date=record_date, status=status
        )
        db.session.add(record)

    db.session.commit()

    # Return updated stats
    return jsonify({
        "ok": True,
        "subject_id": subject_id,
        "status": status,
        "attendance_pct": subject.attendance_percentage,
        "can_skip": subject.can_skip,
        "classes_can_skip": subject.classes_can_skip,
        "subject_status": subject.status,
        "attended": subject.attended_classes,
        "total": subject.marked_total,
    })


@main_bp.route("/api/mark-bulk", methods=["POST"])
@login_required
def api_mark_bulk():
    """AJAX endpoint to mark a whole day at once."""
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data"}), 400

    record_date = data.get("date")
    status = data.get("status")

    try:
        record_date = datetime.strptime(record_date, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return jsonify({"error": "Invalid date"}), 400

    if status not in ("present", "absent"):
        return jsonify({"error": "Invalid status"}), 400

    records = AttendanceRecord.query.filter_by(
        user_id=current_user.id, date=record_date
    ).all()

    updated = 0
    for r in records:
        if r.status == "unmarked":
            r.status = status
            updated += 1

    db.session.commit()
    return jsonify({"ok": True, "updated": updated})


@main_bp.route("/api/stats")
@login_required
def api_stats():
    """Return real-time stats for all subjects."""
    subjects = Subject.query.filter_by(user_id=current_user.id).all()
    result = []
    for s in subjects:
        result.append({
            "id": s.id,
            "name": s.short_name or s.name,
            "full_name": s.name,
            "is_lab": s.is_lab,
            "attended": s.attended_classes,
            "absent": s.absent_classes,
            "unmarked": s.unmarked_classes,
            "total": s.marked_total,
            "percentage": s.attendance_percentage,
            "can_skip": s.can_skip,
            "classes_can_skip": s.classes_can_skip,
            "needed_to_recover": s.classes_needed_to_recover,
            "status": s.status,
            "benchmark": s.benchmark,
        })
    return jsonify(result)
