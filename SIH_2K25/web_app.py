#!/usr/bin/env python3
"""
Student Attendance System - Web Interface
A modern web-based interface for the facial recognition attendance system
"""

import os
import cv2
import json
import pickle
import base64
import pandas as pd
from pathlib import Path
from datetime import datetime, timedelta
from flask import Flask, render_template, request, jsonify, send_from_directory, Response
from flask_cors import CORS
import numpy as np
from threading import Thread, Event
import time
from keras_facenet import FaceNet
from mtcnn.mtcnn import MTCNN

# Import database models
from models import db, db_manager, Student, Attendance, FaceImage, SystemSetting
from database import create_app

# Initialize Flask app with database
app = create_app()
CORS(app)

# ================= CONFIG ======================
PROJECT_ROOT = Path(os.getcwd())
KNOWN_FACES_DIR = PROJECT_ROOT / "known_videos"
UNKNOWN_FACES_DIR = PROJECT_ROOT / "unknown_faces"
RECOGNIZED_FACES_DIR = PROJECT_ROOT / "recognized_faces"

# Create directories if they don't exist
UNKNOWN_FACES_DIR.mkdir(parents=True, exist_ok=True)
RECOGNIZED_FACES_DIR.mkdir(parents=True, exist_ok=True)

# Global variables
camera_active = False
recognition_thread = None
stop_event = Event()
camera = None
embedder = None
detector = None
last_unknown_time = 0  # ⬅️ Track last unknown alert time

# Initialize attendance system later
attendance_system = None

# Telegram config
BOT_TOKEN = '7952627196:AAGqlheIjQ3NcBOXsmoTk-94vNLhziHKywA'
USER_ID = '1846852657'

def save_unknown_face_to_db(filename, img_path, x, y, w, h, confidence):
    """Save unknown face to database with proper app context"""
    try:
        with app.app_context():
            face_image = FaceImage(
                filename=filename,
                image_path=str(img_path),
                captured_at=datetime.now(),
                image_type='unknown',
                face_x=x, face_y=y, face_width=w, face_height=h,
                confidence_score=confidence,
                recognition_status='unknown'
            )
            db.session.add(face_image)
            db.session.commit()
            print(f"✅ Unknown face saved to database: {filename}")
    except Exception as e:
        print(f"⚠️ Error saving unknown face to database: {e}")

def mark_attendance_with_context(name, confidence=None):
    """Mark attendance with proper app context"""
    try:
        with app.app_context():
            success = db_manager.mark_attendance(name, confidence)
            if success:
                print(f"📝 Attendance marked for {name}")
            else:
                print(f"❌ Failed to mark attendance for {name}")
    except Exception as e:
        print(f"❌ Error marking attendance: {e}")

def initialize_camera_system():
    """Initialize camera and AI models - FIXED VERSION"""
    global camera, embedder, detector
    
    if camera is not None:
        try:
            camera.release()
        except:
            pass
        camera = None
    
    try:
        print("🔍 Finding camera (FIXED VERSION)...")
        
        # Try camera indices 0, 1, 2
        for cam_index in [0, 1, 2]:
            print(f"   Trying camera index {cam_index}...")
            cap = cv2.VideoCapture(cam_index, cv2.CAP_DSHOW)
            
            if cap.isOpened():
                ret, test_frame = cap.read()
                if ret and test_frame is not None:
                    print(f"   ✅ Camera {cam_index} works!")
                    break
                else:
                    print(f"   ❌ Camera {cam_index} opened but can't read frames")
                    cap.release()
            else:
                print(f"   ❌ Camera {cam_index} failed to open")
        
        # If DirectShow failed, try without backend
        if not cap.isOpened():
            print("❌ All cameras failed with DirectShow, trying without backend...")
            for cam_index in [0, 1, 2]:
                cap = cv2.VideoCapture(cam_index)
                if cap.isOpened():
                    ret, test_frame = cap.read()
                    if ret and test_frame is not None:
                        print(f"   ✅ Camera {cam_index} works without backend!")
                        break
                    cap.release()
        
        if not cap.isOpened():
            print("❌ No camera found")
            return False
        
        ret, test_frame = cap.read()
        if not ret or test_frame is None:
            print("❌ Camera can't capture frames")
            cap.release()
            return False
        
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        cap.set(cv2.CAP_PROP_FPS, 15)  # Limit FPS for better performance
        
        ret, test_frame = cap.read()
        if not ret:
            print("❌ Camera settings failed")
            cap.release()
            return False
            
        camera = cap
        print("✅ Camera initialized successfully!")
        
        print("🧠 Loading AI models...")
        embedder = FaceNet()
        detector = MTCNN()
        print("✅ All systems ready!")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        if camera:
            camera.release()
            camera = None
        return False

def cosine_similarity(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

def send_telegram_alert_with_image(message, image_path):
    """Send Telegram alert with photo"""
    try:
        import requests
        url_text = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        url_photo = f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto"

        # First send text message
        requests.post(url_text, data={'chat_id': USER_ID, 'text': message})

        # Then send photo
        with open(image_path, 'rb') as img:
            requests.post(url_photo, data={'chat_id': USER_ID}, files={'photo': img})
        
        print("📤 Telegram unknown alert sent with image")
    except Exception as e:
        print(f"❌ Telegram error: {e}")

def mark_attendance(name, confidence=None):
    """Mark attendance in database"""
    try:
        success = db_manager.mark_attendance(name, confidence)
        if success:
            print(f"📝 Attendance marked for {name}")
        else:
            print(f"❌ Failed to mark attendance for {name}")
    except Exception as e:
        print(f"❌ Error marking attendance: {e}")

def generate_frames():
    """Generate camera frames - OPTIMIZED VERSION"""
    global camera_active, last_unknown_time
    
    if camera is None:
        print("❌ Camera not ready")
        return
        
    print("🎥 Starting optimized camera stream...")
    
    known_marked = set()
    frame_count = 0
    last_detection_time = {}  # Track last detection time per student
    
    while camera_active:
        try:
            success, frame = camera.read()
            if not success or frame is None:
                print("❌ Camera read failed")
                break
            
            frame = cv2.flip(frame, 1)
            
            cv2.putText(frame, "CLASSROOM MONITOR - LIVE", (20, 40), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(frame, f"Students: {len(attendance_system.known_faces)}", (20, 80), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            
            if embedder is not None and detector is not None:
                frame_count += 1
                # Process every 10th frame for better performance
                if frame_count % 10 == 0:
                    try:
                        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                        faces = detector.detect_faces(rgb)
                        
                        for face in faces:
                            x, y, w, h = face['box']
                            x, y = max(0, x), max(0, y)
                            confidence = face.get('confidence', 0.0)
                            
                            if confidence < 0.9:
                                continue
                            
                            color = (0, 255, 255)
                            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 3)
                            
                            if w > 60 and h > 60:
                                try:
                                    face_crop = rgb[y:y+h, x:x+w]
                                    resized_face = cv2.resize(face_crop, (160, 160))
                                    embedding = embedder.embeddings([resized_face])[0]
                                    embedding = embedding / np.linalg.norm(embedding)
                                    
                                    best_match = "Unknown"
                                    max_sim = 0.0
                                    best_name = None
                                    for name, known_emb in attendance_system.known_faces.items():
                                        sim = cosine_similarity(embedding, known_emb)
                                        if sim > max_sim:
                                            max_sim = sim
                                            best_name = name
                                    
                                    if max_sim > 0.65:
                                        best_match = best_name
                                        color = (0, 255, 0)
                                        
                                        # Record every detection (no cooldown period)
                                        if max_sim > 0.75:
                                            current_time = time.time()
                                            # Allow multiple detections per student (every 2 seconds minimum)
                                            if best_match not in last_detection_time or (current_time - last_detection_time[best_match]) > 2.0:
                                                mark_attendance_with_context(best_match, max_sim)
                                                last_detection_time[best_match] = current_time
                                                print(f"✅ Recorded attendance for {best_match} at {datetime.now().strftime('%H:%M:%S')}")
                                        
                                        # Show accuracy %
                                        cv2.putText(frame, f"{best_match} ({max_sim*100:.1f}%)", 
                                                    (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 
                                                    0.7, (255, 255, 255), 2)
                                    else:
                                        color = (0, 0, 255)
                                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                                        filename = f"unknown_{timestamp}.jpg"
                                        img_path = UNKNOWN_FACES_DIR / filename

                                        # Save full frame, not cropped face
                                        cv2.imwrite(str(img_path), frame)

                                        # Save to database using proper app context
                                        save_unknown_face_to_db(
                                            filename=filename,
                                            img_path=img_path,
                                            x=x, y=y, w=w, h=h,
                                            confidence=max_sim
                                        )

                                        # Alert only if 10s passed since last alert
                                        if time.time() - last_unknown_time > 10:
                                            alert_msg = f"⚠️ Unknown person detected in the classroom at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                                            send_telegram_alert_with_image(alert_msg, str(img_path))
                                            last_unknown_time = time.time()

                                        cv2.putText(frame, "Unknown", (x, y-10),
                                                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                                    
                                    cv2.rectangle(frame, (x, y), (x + w, y + h), color, 3)
                                except Exception as e:
                                    pass
                    except Exception as e:
                        print(f"⚠️ AI processing error: {e}")
            
            # Encode with optimized JPEG quality
            ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
            if ret:
                frame_bytes = buffer.tobytes()
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
                       
        except Exception as e:
            print(f"❌ Frame error: {e}")
            break

class AttendanceSystem:
    def __init__(self):
        self.known_faces = {}
        self.load_embeddings()

    def load_embeddings(self):
        """Load embeddings from database"""
        try:
            self.known_faces = db_manager.get_student_embeddings()
            print(f"✅ Loaded embeddings for {len(self.known_faces)} students from database.")
        except Exception as e:
            print(f"❌ Failed to load embeddings from database: {e}")
            self.known_faces = {}

    def get_attendance_data(self, date=None):
        """Get attendance data from database"""
        try:
            return db_manager.get_attendance_data(date)
        except Exception as e:
            print(f"❌ Error getting attendance data: {e}")
            return []

    def get_all_attendance_dates(self):
        """Get all attendance dates from database"""
        try:
            # Get unique dates from attendance records
            from models import Attendance
            dates = db.session.query(Attendance.date).distinct().order_by(Attendance.date.desc()).all()
            return [date[0].strftime("%Y-%m-%d") for date in dates]
        except Exception as e:
            print(f"❌ Error getting attendance dates: {e}")
            return []

    def get_student_stats(self):
        """Get student statistics from database"""
        try:
            from models import Student, Attendance
            students = Student.query.filter_by(is_active=True).all()
            student_stats = []

            for student in students:
                attendances = Attendance.query.filter_by(student_id=student.id).all()
                dates_present = [a.date.strftime("%Y-%m-%d") for a in attendances]

                student_stats.append({
                    'name': student.name,
                    'total_days': len(attendances),
                    'dates_present': dates_present
                })

            return student_stats
        except Exception as e:
            print(f"❌ Error getting student stats: {e}")
            return []

# Initialize attendance system within app context
with app.app_context():
    attendance_system = AttendanceSystem()

# ================= WEB ROUTES =================
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/students')
def get_students():
    students = list(attendance_system.known_faces.keys())
    return jsonify({'students': students})

@app.route('/api/attendance')
def get_attendance():
    date = request.args.get('date', datetime.now().strftime("%Y-%m-%d"))
    attendance_data = attendance_system.get_attendance_data(date)
    return jsonify({'attendance': attendance_data, 'date': date})

@app.route('/api/attendance/dates')
def get_attendance_dates():
    dates = attendance_system.get_all_attendance_dates()
    return jsonify({'dates': dates})

@app.route('/api/students/stats')
def get_student_stats():
    stats = attendance_system.get_student_stats()
    return jsonify({'stats': stats})

@app.route('/api/images/recognized/<student_name>')
def get_recognized_images(student_name):
    """Get recognized images for a student from database"""
    try:
        from models import FaceImage
        student = db_manager.get_student_by_name(student_name)
        if not student:
            return jsonify({'images': []})

        face_images = FaceImage.query.filter_by(
            student_id=student.id,
            image_type='recognized'
        ).order_by(FaceImage.captured_at.desc()).all()

        images = []
        for img in face_images:
            images.append({
                'filename': img.filename,
                'timestamp': img.captured_at.strftime("%Y-%m-%d %H:%M:%S"),
                'path': f"/images/recognized/{student_name}/{img.filename}"
            })

        return jsonify({'images': images})
    except Exception as e:
        print(f"❌ Error getting recognized images: {e}")
        return jsonify({'images': []})

@app.route('/api/images/unknown')
def get_unknown_images():
    """Get unknown face images from database"""
    try:
        from models import FaceImage
        face_images = FaceImage.query.filter_by(
            image_type='unknown'
        ).order_by(FaceImage.captured_at.desc()).all()

        images = []
        for img in face_images:
            images.append({
                'filename': img.filename,
                'timestamp': img.captured_at.strftime("%Y-%m-%d %H:%M:%S"),
                'path': f"/images/unknown/{img.filename}"
            })

        return jsonify({'images': images})
    except Exception as e:
        print(f"❌ Error getting unknown images: {e}")
        return jsonify({'images': []})

@app.route('/images/recognized/<student_name>/<filename>')
def serve_recognized_image(student_name, filename):
    return send_from_directory(RECOGNIZED_FACES_DIR / student_name, filename)

@app.route('/images/unknown/<filename>')
def serve_unknown_image(filename):
    return send_from_directory(UNKNOWN_FACES_DIR, filename)

@app.route('/api/camera/status')
def camera_status():
    return jsonify({'active': camera_active})

@app.route('/api/camera/start')
def start_camera():
    global camera_active
    print("📹 Camera start request received")
    
    if camera_active and camera is not None:
        return jsonify({'success': True, 'message': 'Camera already active'})
    
    if camera:
        camera.release()
    
    if initialize_camera_system():
        camera_active = True
        print("✅ Camera started successfully")
        return jsonify({'success': True, 'message': 'Camera started successfully'})
    else:
        camera_active = False
        error_msg = 'Camera initialization failed.'
        print(f"❌ {error_msg}")
        return jsonify({'success': False, 'message': error_msg})

@app.route('/api/camera/stop')
def stop_camera():
    global camera_active, camera
    camera_active = False
    if camera:
        camera.release()
        camera = None
    return jsonify({'success': True, 'message': 'Camera stopped'})

@app.route('/video_feed')
def video_feed():
    def safe_generate():
        try:
            if camera is None or not camera_active:
                placeholder = np.zeros((480, 640, 3), dtype=np.uint8)
                cv2.putText(placeholder, "Click START CAMERA", (180, 240), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
                ret, buffer = cv2.imencode('.jpg', placeholder)
                frame = buffer.tobytes()
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
                return
                
            for frame in generate_frames():
                yield frame
                
        except Exception as e:
            print(f"❌ Video feed error: {e}")
    
    return Response(safe_generate(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/api/system/info')
def system_info():
    info = {
        'total_known_students': len(attendance_system.known_faces),
        'embeddings_loaded': len(attendance_system.known_faces) > 0,
        'total_attendance_days': len(attendance_system.get_all_attendance_dates()),
        'project_root': str(PROJECT_ROOT),
        'last_updated': datetime.now().isoformat()
    }
    return jsonify(info)

# ================= BACKUP ROUTES =================
@app.route('/api/backup/create')
def create_backup():
    """Create a manual backup"""
    try:
        from daily_backup import AttendanceBackup
        backup_system = AttendanceBackup()

        # Create backup for yesterday by default, or specified date
        target_date_str = request.args.get('date')
        if target_date_str:
            from datetime import datetime
            target_date = datetime.strptime(target_date_str, '%Y-%m-%d').date()
        else:
            target_date = None

        success = backup_system.create_daily_backup(target_date)

        if success:
            return jsonify({
                'success': True,
                'message': 'Backup created successfully',
                'backup_date': target_date.strftime('%Y-%m-%d') if target_date else 'yesterday'
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Backup creation failed'
            })

    except Exception as e:
        print(f"❌ Backup error: {e}")
        return jsonify({
            'success': False,
            'message': f'Backup error: {str(e)}'
        })

@app.route('/api/backup/list')
def list_backups():
    """List available backups"""
    try:
        from pathlib import Path
        backup_dir = Path(PROJECT_ROOT) / "backups"

        if not backup_dir.exists():
            return jsonify({'backups': []})

        backups = []
        for backup_folder in backup_dir.glob("backup_*"):
            if backup_folder.is_dir():
                try:
                    date_str = backup_folder.name.replace("backup_", "")
                    from datetime import datetime
                    backup_date = datetime.strptime(date_str, "%Y-%m-%d").date()

                    # Get backup size
                    total_size = sum(f.stat().st_size for f in backup_folder.rglob('*') if f.is_file())

                    # Check if summary exists
                    summary_file = backup_folder / "BACKUP_SUMMARY.txt"
                    has_summary = summary_file.exists()

                    backups.append({
                        'date': date_str,
                        'path': str(backup_folder),
                        'size_mb': round(total_size / (1024 * 1024), 2),
                        'has_summary': has_summary
                    })
                except ValueError:
                    continue

        # Sort by date descending
        backups.sort(key=lambda x: x['date'], reverse=True)

        return jsonify({'backups': backups})

    except Exception as e:
        print(f"❌ Error listing backups: {e}")
        return jsonify({'backups': [], 'error': str(e)})

@app.route('/api/backup/cleanup')
def cleanup_backups():
    """Clean up old backups"""
    try:
        from daily_backup import AttendanceBackup
        days_to_keep = int(request.args.get('days', 30))

        backup_system = AttendanceBackup()
        backup_system.cleanup_old_backups(days_to_keep)

        return jsonify({
            'success': True,
            'message': f'Cleaned up backups older than {days_to_keep} days'
        })

    except Exception as e:
        print(f"❌ Cleanup error: {e}")
        return jsonify({
            'success': False,
            'message': f'Cleanup error: {str(e)}'
        })

# ================= ERROR HANDLERS =================
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    print("🚀 Starting Student Attendance Web Interface")
    print(f"📁 Project Root: {PROJECT_ROOT}")
    print(f"👥 Known Students: {len(attendance_system.known_faces)}")
    print("🌐 Web interface running at:")
    print("   👉 http://localhost:5000")
    print("   👉 http://127.0.0.1:5000")
    
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)
