from datetime import datetime, date
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

DAYS_OF_WEEK = [
    ("mon", "Monday"),
    ("tue", "Tuesday"),
    ("wed", "Wednesday"),
    ("thu", "Thursday"),
    ("fri", "Friday"),
    ("sat", "Saturday"),
    ("sun", "Sunday"),
]

DAY_CODE_TO_WEEKDAY = {"mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6}
WEEKDAY_TO_CODE = {v: k for k, v in DAY_CODE_TO_WEEKDAY.items()}
DAY_NAMES = dict(DAYS_OF_WEEK)


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    setup_complete = db.Column(db.Boolean, default=False)
    semester_start = db.Column(db.Date, nullable=True)
    lab_group = db.Column(db.String(2), nullable=True)  # G1, G2, G3

    # Relationships
    subjects = db.relationship("Subject", backref="user", lazy=True, cascade="all, delete-orphan")
    timetable_entries = db.relationship("TimetableEntry", backref="user", lazy=True, cascade="all, delete-orphan")
    attendance_records = db.relationship("AttendanceRecord", backref="user", lazy=True, cascade="all, delete-orphan")
    uploaded_files = db.relationship("UploadedFile", backref="user", lazy=True, cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.username}>"


class Subject(db.Model):
    __tablename__ = "subjects"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    short_name = db.Column(db.String(20), nullable=True)
    is_lab = db.Column(db.Boolean, default=False)
    benchmark = db.Column(db.Float, default=80.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    timetable_entries = db.relationship("TimetableEntry", backref="subject", lazy=True, cascade="all, delete-orphan")
    attendance_records = db.relationship("AttendanceRecord", backref="subject", lazy=True, cascade="all, delete-orphan")

    @property
    def total_classes(self):
        return AttendanceRecord.query.filter_by(subject_id=self.id).count()

    @property
    def attended_classes(self):
        return AttendanceRecord.query.filter_by(subject_id=self.id, status="present").count()

    @property
    def absent_classes(self):
        return AttendanceRecord.query.filter_by(subject_id=self.id, status="absent").count()

    @property
    def unmarked_classes(self):
        return AttendanceRecord.query.filter_by(subject_id=self.id, status="unmarked").count()

    @property
    def marked_total(self):
        return self.attended_classes + self.absent_classes

    @property
    def attendance_percentage(self):
        marked = self.marked_total
        if marked == 0:
            return 100.0
        return round((self.attended_classes / marked) * 100, 2)

    @property
    def can_skip(self):
        marked = self.marked_total
        if marked == 0:
            return True
        future_total = marked + 1
        future_pct = (self.attended_classes / future_total) * 100
        return future_pct >= self.benchmark

    @property
    def classes_can_skip(self):
        attended = self.attended_classes
        total = self.marked_total
        if total == 0:
            return 0
        skippable = 0
        while True:
            total += 1
            pct = (attended / total) * 100
            if pct < self.benchmark:
                break
            skippable += 1
            if skippable > 1000:
                break
        return skippable

    @property
    def classes_needed_to_recover(self):
        if self.attendance_percentage >= self.benchmark:
            return 0
        needed = 0
        attended = self.attended_classes
        total = self.marked_total
        while True:
            attended += 1
            total += 1
            needed += 1
            pct = (attended / total) * 100
            if pct >= self.benchmark:
                break
            if needed > 1000:
                return -1
        return needed

    @property
    def status(self):
        pct = self.attendance_percentage
        if pct >= self.benchmark + 5:
            return "safe"
        elif pct >= self.benchmark:
            return "warning"
        else:
            return "danger"

    def __repr__(self):
        return f"<Subject {self.name}>"


class TimetableEntry(db.Model):
    __tablename__ = "timetable_entries"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id"), nullable=False)
    day_of_week = db.Column(db.String(3), nullable=False)
    start_time = db.Column(db.String(5), nullable=False)
    end_time = db.Column(db.String(5), nullable=False)
    room = db.Column(db.String(50), nullable=True)

    def __repr__(self):
        return f"<TimetableEntry {self.day_of_week} {self.start_time}>"


class AttendanceRecord(db.Model):
    __tablename__ = "attendance_records"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id"), nullable=False)
    date = db.Column(db.Date, nullable=False, default=date.today)
    status = db.Column(db.String(10), nullable=False, default="unmarked")  # present, absent, unmarked
    note = db.Column(db.String(200), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint("user_id", "subject_id", "date", name="uq_user_subject_date"),
    )

    def __repr__(self):
        return f"<AttendanceRecord {self.date} {self.status}>"


class UploadedFile(db.Model):
    __tablename__ = "uploaded_files"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<UploadedFile {self.original_filename}>"
