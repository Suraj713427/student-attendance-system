#!/usr/bin/env python3
"""
Database models for Student Attendance System
Using SQLAlchemy for robust data management
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import numpy as np
import pickle
import base64
from pathlib import Path

# Initialize SQLAlchemy
db = SQLAlchemy()

class Student(db.Model):
    """Student model with face embeddings"""
    __tablename__ = 'students'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    roll_number = db.Column(db.String(20), unique=True, nullable=True)
    email = db.Column(db.String(120), nullable=True)
    phone = db.Column(db.String(20), nullable=True)

    # Face embeddings stored as binary data
    face_embedding = db.Column(db.LargeBinary, nullable=False)  # Pickled numpy array

    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

    # Training data info
    training_video_path = db.Column(db.String(500), nullable=True)
    embedding_quality_score = db.Column(db.Float, default=0.0)

    # Relationships
    attendances = db.relationship('Attendance', backref='student', lazy=True, cascade='all, delete-orphan')
    face_images = db.relationship('FaceImage', backref='student', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Student {self.name}>'

    def set_embedding(self, embedding_array):
        """Store numpy array as binary data"""
        self.face_embedding = pickle.dumps(embedding_array.astype(np.float32))

    def get_embedding(self):
        """Retrieve numpy array from binary data"""
        if self.face_embedding:
            return pickle.loads(self.face_embedding)
        return None

class Attendance(db.Model):
    """Attendance records"""
    __tablename__ = 'attendance'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)

    # Date and time
    date = db.Column(db.Date, nullable=False, index=True)
    check_in_time = db.Column(db.Time, nullable=False)
    check_out_time = db.Column(db.Time, nullable=True)

    # Location/class info
    classroom = db.Column(db.String(50), nullable=True)
    subject = db.Column(db.String(100), nullable=True)

    # Recognition details
    confidence_score = db.Column(db.Float, nullable=True)  # Recognition confidence
    recognition_method = db.Column(db.String(20), default='face')  # face, manual, etc.

    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Status
    status = db.Column(db.String(20), default='present')  # present, late, absent

    __table_args__ = (
        db.UniqueConstraint('student_id', 'date', name='unique_student_date'),
    )

    def __repr__(self):
        return f'<Attendance {self.student.name} on {self.date}>'

class FaceImage(db.Model):
    """Stored face images for gallery and verification"""
    __tablename__ = 'face_images'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=True)  # NULL for unknown faces

    # Image data
    filename = db.Column(db.String(200), nullable=False)
    image_path = db.Column(db.String(500), nullable=False)  # Relative path
    image_data = db.Column(db.LargeBinary, nullable=True)  # Optional: store image data directly

    # Metadata
    captured_at = db.Column(db.DateTime, nullable=False, index=True)
    image_type = db.Column(db.String(20), nullable=False)  # 'recognized', 'unknown', 'training'

    # Face detection info
    face_x = db.Column(db.Integer, nullable=True)
    face_y = db.Column(db.Integer, nullable=True)
    face_width = db.Column(db.Integer, nullable=True)
    face_height = db.Column(db.Integer, nullable=True)

    # Recognition info
    confidence_score = db.Column(db.Float, nullable=True)
    recognition_status = db.Column(db.String(20), default='unknown')  # recognized, unknown, failed

    # Telegram alert info
    telegram_alert_sent = db.Column(db.Boolean, default=False)
    telegram_message_id = db.Column(db.String(50), nullable=True)

    def __repr__(self):
        return f'<FaceImage {self.filename} - {self.image_type}>'

class SystemSetting(db.Model):
    """System configuration stored in database"""
    __tablename__ = 'system_settings'

    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(100), unique=True, nullable=False)
    value = db.Column(db.Text, nullable=True)  # JSON string for complex values
    value_type = db.Column(db.String(20), default='string')  # string, int, float, bool, json

    # Metadata
    description = db.Column(db.Text, nullable=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    updated_by = db.Column(db.String(100), nullable=True)

    def __repr__(self):
        return f'<SystemSetting {self.key}={self.value}>'

    def get_value(self):
        """Get typed value"""
        if self.value_type == 'int':
            return int(self.value)
        elif self.value_type == 'float':
            return float(self.value)
        elif self.value_type == 'bool':
            return self.value.lower() in ('true', '1', 'yes')
        elif self.value_type == 'json':
            import json
            return json.loads(self.value)
        return self.value

    def set_value(self, value):
        """Set typed value"""
        if isinstance(value, bool):
            self.value_type = 'bool'
            self.value = str(value).lower()
        elif isinstance(value, int):
            self.value_type = 'int'
            self.value = str(value)
        elif isinstance(value, float):
            self.value_type = 'float'
            self.value = str(value)
        elif isinstance(value, (list, dict)):
            import json
            self.value_type = 'json'
            self.value = json.dumps(value)
        else:
            self.value_type = 'string'
            self.value = str(value)

class DatabaseManager:
    """Database operations manager"""

    def __init__(self, app=None):
        if app:
            self.init_app(app)

    def init_app(self, app):
        """Initialize with Flask app"""
        db.init_app(app)

        # Create tables
        with app.app_context():
            db.create_all()

    def migrate_from_files(self):
        """Migrate existing file-based data to database"""
        print("🔄 Starting data migration from files to database...")

        # Migrate embeddings
        self._migrate_embeddings()

        # Migrate attendance data
        self._migrate_attendance()

        # Migrate face images
        self._migrate_face_images()

        print("✅ Data migration completed!")

    def _migrate_embeddings(self):
        """Migrate embeddings.pickle to database"""
        embeddings_file = Path("embeddings.pickle")
        if not embeddings_file.exists():
            print("⚠️ No embeddings file found")
            return

        try:
            with open(embeddings_file, 'rb') as f:
                embeddings_dict = pickle.load(f)

            for name, embedding in embeddings_dict.items():
                # Check if student already exists
                student = Student.query.filter_by(name=name).first()
                if not student:
                    student = Student(name=name)
                    student.set_embedding(embedding)
                    db.session.add(student)
                    print(f"✅ Migrated student: {name}")
                else:
                    print(f"⚠️ Student {name} already exists, skipping")

            db.session.commit()
            print(f"✅ Migrated {len(embeddings_dict)} student embeddings")

        except Exception as e:
            print(f"❌ Error migrating embeddings: {e}")
            db.session.rollback()

    def _migrate_attendance(self):
        """Migrate CSV attendance files to database"""
        import pandas as pd
        from pathlib import Path

        attendance_files = list(Path(".").glob("attendance_*.csv"))
        migrated_count = 0

        for csv_file in attendance_files:
            try:
                df = pd.read_csv(csv_file)
                date_str = csv_file.stem.replace("attendance_", "")
                attendance_date = datetime.strptime(date_str, "%Y-%m-%d").date()

                for _, row in df.iterrows():
                    student_name = row['Name']
                    time_str = row['Time']

                    # Find student
                    student = Student.query.filter_by(name=student_name).first()
                    if not student:
                        # Create student if not exists
                        student = Student(name=student_name)
                        db.session.add(student)
                        db.session.flush()

                    # Check if attendance already exists
                    existing = Attendance.query.filter_by(
                        student_id=student.id,
                        date=attendance_date
                    ).first()

                    if not existing:
                        attendance = Attendance(
                            student_id=student.id,
                            date=attendance_date,
                            check_in_time=datetime.strptime(time_str, "%H:%M:%S").time()
                        )
                        db.session.add(attendance)
                        migrated_count += 1

                db.session.commit()
                print(f"✅ Migrated attendance from {csv_file.name}")

            except Exception as e:
                print(f"❌ Error migrating {csv_file.name}: {e}")
                db.session.rollback()

        print(f"✅ Migrated {migrated_count} attendance records")

    def _migrate_face_images(self):
        """Migrate face images to database"""
        # Migrate recognized faces
        recognized_dir = Path("recognized_faces")
        if recognized_dir.exists():
            for student_dir in recognized_dir.iterdir():
                if student_dir.is_dir():
                    student_name = student_dir.name
                    student = Student.query.filter_by(name=student_name).first()

                    for img_file in student_dir.glob("*.jpg"):
                        self._add_face_image(img_file, 'recognized', student.id if student else None)

        # Migrate unknown faces
        unknown_dir = Path("unknown_faces")
        if unknown_dir.exists():
            for img_file in unknown_dir.glob("unknown_*.jpg"):
                self._add_face_image(img_file, 'unknown', None)

        print("✅ Migrated face images")

    def _add_face_image(self, img_path, img_type, student_id):
        """Add face image to database"""
        try:
            # Extract timestamp from filename
            filename = img_path.name
            if img_type == 'unknown':
                timestamp_str = filename.replace("unknown_", "").replace(".jpg", "")
            else:
                timestamp_str = filename.replace(".jpg", "")

            captured_at = datetime.strptime(timestamp_str, "%Y%m%d_%H%M%S")

            face_image = FaceImage(
                student_id=student_id,
                filename=filename,
                image_path=str(img_path),
                captured_at=captured_at,
                image_type=img_type
            )

            db.session.add(face_image)

        except Exception as e:
            print(f"⚠️ Error adding face image {img_path}: {e}")

    # Utility methods
    def get_student_by_name(self, name):
        """Get student by name"""
        return Student.query.filter_by(name=name, is_active=True).first()

    def get_students(self):
        """Get all active students"""
        return Student.query.filter_by(is_active=True).all()

    def mark_attendance(self, student_name, confidence=None):
        """Mark attendance for student - CREATE NEW RECORD EVERY TIME"""
        student = self.get_student_by_name(student_name)
        if not student:
            return False

        # Create new attendance record every time (no checking for existing)
        attendance = Attendance(
            student_id=student.id,
            date=datetime.utcnow().date(),
            check_in_time=datetime.utcnow().time(),
            confidence_score=confidence,
            recognition_method='face'
        )
        db.session.add(attendance)
        db.session.commit()
        return True

    def get_attendance_data(self, date=None):
        """Get attendance data for date"""
        if date is None:
            date = datetime.utcnow().date()

        attendances = Attendance.query.filter_by(date=date).all()
        return [{
            'Name': a.student.name,
            'Time': str(a.check_in_time),
            'Status': a.status
        } for a in attendances]

    def get_student_embeddings(self):
        """Get all student embeddings as dict"""
        students = self.get_students()
        return {student.name: student.get_embedding() for student in students if student.get_embedding() is not None}

# Global database manager instance
db_manager = DatabaseManager()