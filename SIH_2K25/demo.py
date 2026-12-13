#!/usr/bin/env python3
"""
Demo script for Student Attendance System
Shows system capabilities and generates sample data
"""

import os
import json
import time
import random
from datetime import datetime, timedelta
from pathlib import Path
import pandas as pd

def create_demo_attendance_data():
    """Create sample attendance data for demonstration"""
    print("📊 Creating demo attendance data...")
    
    students = ['Bishal', 'Kinshuk', 'Lija', 'Suhana', 'Suraj']
    
    # Create attendance for the last 7 days
    for i in range(7):
        date = datetime.now() - timedelta(days=i)
        date_str = date.strftime("%Y-%m-%d")
        filename = f"attendance_{date_str}.csv"
        
        # Skip if file already exists
        if os.path.exists(filename):
            print(f"  ✅ {filename} already exists")
            continue
        
        # Generate random attendance
        attendance_data = []
        present_students = random.sample(students, random.randint(2, 5))
        
        for student in present_students:
            # Random time between 8:00 and 10:00
            hour = random.randint(8, 9)
            minute = random.randint(0, 59)
            second = random.randint(0, 59)
            time_str = f"{hour:02d}:{minute:02d}:{second:02d}"
            
            attendance_data.append({
                'Name': student,
                'Time': time_str
            })
        
        # Sort by time
        attendance_data.sort(key=lambda x: x['Time'])
        
        # Save to CSV
        df = pd.DataFrame(attendance_data)
        df.to_csv(filename, index=False)
        print(f"  ✅ Created {filename} with {len(attendance_data)} records")

def show_system_info():
    """Display system information"""
    print("🎓 Student Attendance System - Demo")
    print("=" * 50)
    
    # Check embeddings
    if os.path.exists('embeddings.pickle'):
        print("✅ Face embeddings: Available")
    else:
        print("❌ Face embeddings: Not found")
    
    # Check known videos
    known_videos_path = Path("known_videos")
    if known_videos_path.exists():
        video_files = list(known_videos_path.glob("*.mp4")) + \
                     list(known_videos_path.glob("*.avi")) + \
                     list(known_videos_path.glob("*.mov")) + \
                     list(known_videos_path.glob("*.mkv"))
        print(f"📹 Known student videos: {len(video_files)}")
        for video in video_files:
            print(f"   - {video.stem}")
    else:
        print("❌ Known videos directory: Not found")
    
    # Check attendance files
    attendance_files = list(Path(".").glob("attendance_*.csv"))
    print(f"📅 Attendance files: {len(attendance_files)}")
    
    # Check web interface files
    web_files = [
        "web_app.py",
        "templates/index.html", 
        "static/css/style.css",
        "static/js/dashboard.js"
    ]
    
    all_web_files_exist = all(os.path.exists(f) for f in web_files)
    print(f"🌐 Web interface: {'✅ Ready' if all_web_files_exist else '❌ Missing files'}")

def show_api_demo():
    """Demonstrate API endpoints"""
    print("\n🔗 API Endpoints Available:")
    print("   GET  /                           - Web Dashboard")
    print("   GET  /api/system/info           - System Information")
    print("   GET  /api/students              - List of Students")
    print("   GET  /api/attendance            - Today's Attendance")
    print("   GET  /api/attendance?date=YYYY-MM-DD - Attendance by Date")
    print("   GET  /api/attendance/dates      - Available Dates")
    print("   GET  /api/students/stats        - Student Statistics")
    print("   GET  /api/images/recognized/<student> - Student Images")
    print("   GET  /api/images/unknown        - Unknown Face Images")

def show_usage_instructions():
    """Show how to use the system"""
    print("\n🚀 How to Use:")
    print("1. Start the web interface:")
    print("   python start_web_server.py")
    print("   OR")
    print("   python web_app.py")
    print()
    print("2. Open web browser and go to:")
    print("   http://localhost:5000")
    print()
    print("3. For face recognition:")
    print("   python main.py")
    print()
    print("4. To generate embeddings:")
    print("   python generate_embeddings.py")

def show_features():
    """Show system features"""
    print("\n✨ Features:")
    features = [
        "Real-time face recognition using MTCNN + FaceNet",
        "Modern responsive web dashboard",
        "Attendance tracking with CSV export",
        "Image gallery for recognized/unknown faces",
        "Real-time statistics and charts",
        "Telegram notifications for alerts",
        "RESTful API for integration",
        "Automatic health checks and validation",
        "Cross-platform compatibility (Windows/Linux/macOS)"
    ]
    
    for i, feature in enumerate(features, 1):
        print(f"   {i}. {feature}")

def run_quick_test():
    """Run a quick system test"""
    print("\n🧪 Quick System Test:")
    
    # Test imports
    try:
        import flask
        import cv2
        import numpy
        import pandas
        print("✅ Core dependencies importable")
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    
    # Test AI dependencies
    try:
        import tensorflow
        import keras_facenet
        import mtcnn
        print("✅ AI dependencies importable")
    except ImportError as e:
        print(f"⚠️  AI dependency warning: {e}")
    
    # Test web app creation
    try:
        from web_app import app
        print("✅ Web application can be created")
    except Exception as e:
        print(f"❌ Web app error: {e}")
        return False
    
    return True

def main():
    """Main demo function"""
    show_system_info()
    show_features()
    show_api_demo()
    show_usage_instructions()
    
    print("\n" + "=" * 50)
    
    # Ask if user wants to create demo data
    try:
        response = input("\n🤔 Create demo attendance data? (y/n): ").lower().strip()
        if response == 'y':
            create_demo_attendance_data()
            print("✅ Demo data created!")
    except KeyboardInterrupt:
        print("\n👋 Demo cancelled")
        return
    
    # Run quick test
    print("\n" + "=" * 50)
    if run_quick_test():
        print("\n🎉 System appears to be working correctly!")
        print("\n🚀 Ready to start:")
        print("   python start_web_server.py")
    else:
        print("\n❌ System has issues. Run health_check.py for details")

if __name__ == "__main__":
    main()
