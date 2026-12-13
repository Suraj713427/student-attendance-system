#!/usr/bin/env python3
"""
Daily Backup System for Student Attendance System
Creates comprehensive backups of attendance data, student records, and system data
"""

import os
import csv
import json
import sqlite3
import shutil
from datetime import datetime, timedelta
from pathlib import Path
import pandas as pd

# Import database models
from models import db, Student, Attendance, FaceImage
from database import create_app

class AttendanceBackup:
    """Comprehensive backup system for attendance data"""

    def __init__(self):
        self.project_root = Path(os.getcwd())
        self.backup_root = self.project_root / "backups"
        self.backup_root.mkdir(exist_ok=True)

        # Initialize Flask app for database access
        self.app = create_app()

    def create_daily_backup(self, target_date=None):
        """Create a complete backup for the specified date (default: yesterday)"""
        if target_date is None:
            target_date = datetime.now().date() - timedelta(days=1)

        backup_date_str = target_date.strftime("%Y-%m-%d")
        daily_backup_dir = self.backup_root / f"backup_{backup_date_str}"
        daily_backup_dir.mkdir(exist_ok=True)

        print(f"🔄 Creating backup for {backup_date_str}...")

        with self.app.app_context():
            try:
                # Backup attendance data
                self._backup_attendance_data(daily_backup_dir, target_date)

                # Backup student records
                self._backup_student_data(daily_backup_dir)

                # Backup face images metadata
                self._backup_face_images_data(daily_backup_dir, target_date)

                # Backup system statistics
                self._backup_system_stats(daily_backup_dir, target_date)

                # Create complete database backups
                self._backup_database_json(daily_backup_dir)
                self._backup_database_sql(daily_backup_dir)

                # Create summary report
                self._create_backup_summary(daily_backup_dir, target_date)

                # Compress backup (optional)
                self._compress_backup(daily_backup_dir)

                print(f"✅ Backup completed successfully: {daily_backup_dir}")
                return True

            except Exception as e:
                print(f"❌ Backup failed: {e}")
                return False

    def _backup_attendance_data(self, backup_dir, target_date):
        """Backup attendance records for the specified date"""
        attendances = Attendance.query.filter_by(date=target_date).all()

        attendance_file = backup_dir / f"attendance_{target_date.strftime('%Y-%m-%d')}.csv"

        with open(attendance_file, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [
                'student_name', 'roll_number', 'email', 'date', 'check_in_time',
                'check_out_time', 'status', 'confidence_score', 'recognition_method',
                'classroom', 'subject', 'created_at'
            ]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()

            for attendance in attendances:
                writer.writerow({
                    'student_name': attendance.student.name if attendance.student else 'Unknown',
                    'roll_number': attendance.student.roll_number if attendance.student else '',
                    'email': attendance.student.email if attendance.student else '',
                    'date': attendance.date.strftime('%Y-%m-%d'),
                    'check_in_time': attendance.check_in_time.strftime('%H:%M:%S') if attendance.check_in_time else '',
                    'check_out_time': attendance.check_out_time.strftime('%H:%M:%S') if attendance.check_out_time else '',
                    'status': attendance.status,
                    'confidence_score': f"{attendance.confidence_score:.2f}" if attendance.confidence_score else '',
                    'recognition_method': attendance.recognition_method,
                    'classroom': attendance.classroom or '',
                    'subject': attendance.subject or '',
                    'created_at': attendance.created_at.strftime('%Y-%m-%d %H:%M:%S')
                })

        print(f"📊 Backed up {len(attendances)} attendance records")

    def _backup_student_data(self, backup_dir):
        """Backup all student records"""
        students = Student.query.filter_by(is_active=True).all()

        students_file = backup_dir / "students.csv"

        with open(students_file, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [
                'id', 'name', 'roll_number', 'email', 'phone', 'created_at',
                'training_video_path', 'embedding_quality_score', 'is_active'
            ]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()

            for student in students:
                writer.writerow({
                    'id': student.id,
                    'name': student.name,
                    'roll_number': student.roll_number or '',
                    'email': student.email or '',
                    'phone': student.phone or '',
                    'created_at': student.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                    'training_video_path': student.training_video_path or '',
                    'embedding_quality_score': f"{student.embedding_quality_score:.2f}" if student.embedding_quality_score else '',
                    'is_active': student.is_active
                })

        print(f"👥 Backed up {len(students)} student records")

    def _backup_face_images_data(self, backup_dir, target_date):
        """Backup face images metadata for the specified date"""
        # Get face images from the target date
        start_date = datetime.combine(target_date, datetime.min.time())
        end_date = datetime.combine(target_date, datetime.max.time())

        face_images = FaceImage.query.filter(
            FaceImage.captured_at >= start_date,
            FaceImage.captured_at <= end_date
        ).all()

        face_images_file = backup_dir / f"face_images_{target_date.strftime('%Y-%m-%d')}.csv"

        with open(face_images_file, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [
                'id', 'student_name', 'filename', 'image_path', 'image_type',
                'captured_at', 'face_x', 'face_y', 'face_width', 'face_height',
                'confidence_score', 'recognition_status'
            ]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()

            for face_image in face_images:
                writer.writerow({
                    'id': face_image.id,
                    'student_name': face_image.student.name if face_image.student else 'Unknown',
                    'filename': face_image.filename,
                    'image_path': face_image.image_path,
                    'image_type': face_image.image_type,
                    'captured_at': face_image.captured_at.strftime('%Y-%m-%d %H:%M:%S'),
                    'face_x': face_image.face_x or '',
                    'face_y': face_image.face_y or '',
                    'face_width': face_image.face_width or '',
                    'face_height': face_image.face_height or '',
                    'confidence_score': f"{face_image.confidence_score:.2f}" if face_image.confidence_score else '',
                    'recognition_status': face_image.recognition_status
                })

        print(f"🖼️ Backed up {len(face_images)} face image records")

    def _backup_system_stats(self, backup_dir, target_date):
        """Backup system statistics and summary"""
        with self.app.app_context():
            # Get statistics
            total_students = Student.query.filter_by(is_active=True).count()
            total_attendance = Attendance.query.filter_by(date=target_date).count()
            total_face_images = FaceImage.query.count()

            # Get attendance by status
            present_count = Attendance.query.filter_by(date=target_date, status='present').count()
            late_count = Attendance.query.filter_by(date=target_date, status='late').count()
            absent_count = Attendance.query.filter_by(date=target_date, status='absent').count()

            stats = {
                'backup_date': target_date.strftime('%Y-%m-%d'),
                'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'total_students': total_students,
                'attendance_records': total_attendance,
                'present_count': present_count,
                'late_count': late_count,
                'absent_count': absent_count,
                'face_images_total': total_face_images,
                'attendance_rate': f"{(present_count / total_students * 100):.1f}%" if total_students > 0 else "0%"
            }

            stats_file = backup_dir / "system_stats.json"
            with open(stats_file, 'w', encoding='utf-8') as f:
                json.dump(stats, f, indent=2, ensure_ascii=False)

            print(f"📈 System statistics backed up")

    def _backup_database_json(self, backup_dir):
        """Create a complete JSON backup of the entire database"""
        print("📄 Creating complete database JSON backup...")

        # Get all data from each table
        students_data = []
        attendances_data = []
        face_images_data = []

        # Export students
        students = Student.query.all()
        for student in students:
            student_dict = {
                'id': student.id,
                'name': student.name,
                'roll_number': student.roll_number,
                'email': student.email,
                'phone': student.phone,
                'face_embedding': student.get_embedding().tolist() if student.face_embedding else None,
                'created_at': student.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'updated_at': student.updated_at.strftime('%Y-%m-%d %H:%M:%S'),
                'is_active': student.is_active,
                'training_video_path': student.training_video_path,
                'embedding_quality_score': student.embedding_quality_score
            }
            students_data.append(student_dict)

        # Export attendances
        attendances = Attendance.query.all()
        for attendance in attendances:
            attendance_dict = {
                'id': attendance.id,
                'student_id': attendance.student_id,
                'date': attendance.date.strftime('%Y-%m-%d'),
                'check_in_time': attendance.check_in_time.strftime('%H:%M:%S') if attendance.check_in_time else None,
                'check_out_time': attendance.check_out_time.strftime('%H:%M:%S') if attendance.check_out_time else None,
                'status': attendance.status,
                'confidence_score': attendance.confidence_score,
                'recognition_method': attendance.recognition_method,
                'classroom': attendance.classroom,
                'subject': attendance.subject,
                'created_at': attendance.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'updated_at': attendance.updated_at.strftime('%Y-%m-%d %H:%M:%S')
            }
            attendances_data.append(attendance_dict)

        # Export face images
        face_images = FaceImage.query.all()
        for face_image in face_images:
            face_image_dict = {
                'id': face_image.id,
                'student_id': face_image.student_id,
                'filename': face_image.filename,
                'image_path': face_image.image_path,
                'image_type': face_image.image_type,
                'captured_at': face_image.captured_at.strftime('%Y-%m-%d %H:%M:%S'),
                'face_x': face_image.face_x,
                'face_y': face_image.face_y,
                'face_width': face_image.face_width,
                'face_height': face_image.face_height,
                'confidence_score': face_image.confidence_score,
                'recognition_status': face_image.recognition_status
            }
            face_images_data.append(face_image_dict)

        # Create complete database JSON
        database_backup = {
            'backup_info': {
                'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'database_version': '1.0',
                'backup_type': 'complete_database_json'
            },
            'students': students_data,
            'attendances': attendances_data,
            'face_images': face_images_data
        }

        json_file = backup_dir / "database_backup.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(database_backup, f, indent=2, ensure_ascii=False)

        print(f"✅ Complete database JSON backup created: {len(students_data)} students, {len(attendances_data)} attendances, {len(face_images_data)} face images")

    def _backup_database_sql(self, backup_dir):
        """Create an SQL dump file for complete database restoration"""
        print("🗃️ Creating complete database SQL backup...")

        # Get database path from config
        from database import DATABASE_URL
        if 'sqlite:///' in DATABASE_URL:
            db_path = DATABASE_URL.replace('sqlite:///', '')
        else:
            print("❌ SQL backup only supported for SQLite databases")
            return

        # Connect to database and create SQL dump
        conn = sqlite3.connect(db_path)
        sql_dump = ""

        # Get all table schemas
        cursor = conn.cursor()

        # Get all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()

        for table in tables:
            table_name = table[0]

            # Skip SQLite internal tables
            if table_name.startswith('sqlite_'):
                continue

            # Get table schema
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()

            # Get table data
            cursor.execute(f"SELECT * FROM {table_name}")
            rows = cursor.fetchall()

            if rows:
                # Create INSERT statements
                column_names = [col[1] for col in columns]
                placeholders = ','.join(['?' for _ in column_names])

                for row in rows:
                    # Convert bytes to hex for BLOB fields
                    processed_row = []
                    for i, value in enumerate(row):
                        if isinstance(value, bytes):
                            processed_row.append(f"X'{value.hex()}'")
                        else:
                            processed_row.append(repr(value))

                    values_str = ','.join(str(v) for v in processed_row)
                    sql_dump += f"INSERT INTO {table_name} ({','.join(column_names)}) VALUES ({values_str});\n"

        conn.close()

        # Save SQL dump
        sql_file = backup_dir / "database_backup.sql"
        with open(sql_file, 'w', encoding='utf-8') as f:
            f.write("-- Student Attendance System Database Backup\n")
            f.write(f"-- Created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("-- This file can be used to restore the database\n\n")
            f.write("BEGIN TRANSACTION;\n\n")
            f.write(sql_dump)
            f.write("\nCOMMIT;\n")

        print(f"✅ Complete database SQL backup created")

    def _create_backup_summary(self, backup_dir, target_date):
        """Create a human-readable backup summary"""
        summary_file = backup_dir / "BACKUP_SUMMARY.txt"

        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write("=" * 60 + "\n")
            f.write("STUDENT ATTENDANCE SYSTEM - DAILY BACKUP SUMMARY\n")
            f.write("=" * 60 + "\n\n")

            f.write(f"Backup Date: {target_date.strftime('%Y-%m-%d')}\n")
            f.write(f"Created At: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

            # Read stats from JSON file
            stats_file = backup_dir / "system_stats.json"
            if stats_file.exists():
                with open(stats_file, 'r', encoding='utf-8') as stats_f:
                    stats = json.load(stats_f)

                f.write("SYSTEM STATISTICS:\n")
                f.write("-" * 30 + "\n")
                f.write(f"Total Active Students: {stats['total_students']}\n")
                f.write(f"Attendance Records: {stats['attendance_records']}\n")
                f.write(f"Present: {stats['present_count']}\n")
                f.write(f"Late: {stats['late_count']}\n")
                f.write(f"Absent: {stats['absent_count']}\n")
                f.write(f"Attendance Rate: {stats['attendance_rate']}\n")
                f.write(f"Total Face Images: {stats['face_images_total']}\n\n")

            f.write("BACKUP FILES:\n")
            f.write("-" * 30 + "\n")
            for file_path in backup_dir.glob("*"):
                if file_path.is_file():
                    size_kb = file_path.stat().st_size / 1024
                    f.write(f"• {file_path.name} ({size_kb:.1f} KB)\n")

            f.write("\n")
            f.write("BACKUP LOCATION: " + str(backup_dir) + "\n")
            f.write("=" * 60 + "\n")

        print(f"📝 Backup summary created")

    def _compress_backup(self, backup_dir):
        """Compress the backup directory (optional)"""
        try:
            import zipfile

            zip_path = backup_dir.parent / f"{backup_dir.name}.zip"
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for file_path in backup_dir.rglob("*"):
                    if file_path.is_file():
                        zipf.write(file_path, file_path.relative_to(backup_dir.parent))

            print(f"📦 Backup compressed: {zip_path}")
            return zip_path

        except ImportError:
            print("⚠️ zipfile not available, skipping compression")
            return None

    def cleanup_old_backups(self, days_to_keep=30):
        """Clean up backups older than specified days"""
        cutoff_date = datetime.now() - timedelta(days=days_to_keep)

        cleaned_count = 0
        for backup_dir in self.backup_root.glob("backup_*"):
            if backup_dir.is_dir():
                try:
                    # Extract date from directory name
                    date_str = backup_dir.name.replace("backup_", "")
                    backup_date = datetime.strptime(date_str, "%Y-%m-%d").date()

                    if backup_date < cutoff_date.date():
                        shutil.rmtree(backup_dir)
                        cleaned_count += 1
                        print(f"🗑️ Cleaned up old backup: {backup_dir.name}")
                except ValueError:
                    continue

        if cleaned_count > 0:
            print(f"✅ Cleaned up {cleaned_count} old backups")
        else:
            print("ℹ️ No old backups to clean up")

def main():
    """Main function for daily backup"""
    print("🔄 Starting Daily Attendance Backup...")
    print("=" * 50)

    backup_system = AttendanceBackup()

    # Create backup for yesterday
    success = backup_system.create_daily_backup()

    if success:
        # Optional: Clean up old backups (keep last 30 days)
        backup_system.cleanup_old_backups(days_to_keep=30)

        print("\n✅ Daily backup completed successfully!")
        print("📁 Backup location: " + str(backup_system.backup_root))
    else:
        print("\n❌ Daily backup failed!")
        return 1

    return 0

if __name__ == "__main__":
    exit(main())