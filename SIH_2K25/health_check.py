#!/usr/bin/env python3
"""
Health Check Script for Student Attendance System
Validates system components and dependencies
"""

import os
import sys
import importlib
from pathlib import Path

def check_file_exists(filepath, description):
    """Check if a file exists"""
    if os.path.exists(filepath):
        print(f"✅ {description}: {filepath}")
        return True
    else:
        print(f"❌ {description}: {filepath} (MISSING)")
        return False

def check_directory_exists(dirpath, description):
    """Check if a directory exists"""
    if os.path.exists(dirpath) and os.path.isdir(dirpath):
        print(f"✅ {description}: {dirpath}")
        return True
    else:
        print(f"❌ {description}: {dirpath} (MISSING)")
        return False

def check_import(module_name, package_name=None):
    """Check if a module can be imported"""
    try:
        importlib.import_module(module_name)
        print(f"✅ {package_name or module_name}")
        return True
    except ImportError:
        print(f"❌ {package_name or module_name} (NOT INSTALLED)")
        return False

def main():
    print("🏥 Student Attendance System - Health Check")
    print("=" * 50)
    
    all_good = True
    
    # Check Python version
    print(f"\n🐍 Python Version: {sys.version.split()[0]}")
    if sys.version_info < (3, 7):
        print("❌ Python 3.7+ required")
        all_good = False
    else:
        print("✅ Python version compatible")
    
    # Check core files
    print("\n📁 Core Files:")
    files_to_check = [
        ("main.py", "Main recognition script"),
        ("web_app.py", "Web application"),
        ("generate_embeddings.py", "Embedding generator"),
        ("start_web_server.py", "Startup script"),
        ("requirements.txt", "Dependencies list"),
        ("README.md", "Documentation")
    ]
    
    for filepath, description in files_to_check:
        if not check_file_exists(filepath, description):
            all_good = False
    
    # Check directories
    print("\n📂 Directories:")
    directories_to_check = [
        ("templates", "HTML templates"),
        ("static", "Static assets"),
        ("static/css", "CSS files"),
        ("static/js", "JavaScript files"),
        ("known_videos", "Known student videos"),
        ("unknown_faces", "Unknown face images"),
        ("recognized_faces", "Recognized face images")
    ]
    
    for dirpath, description in directories_to_check:
        if not check_directory_exists(dirpath, description):
            all_good = False
    
    # Check web files
    print("\n🌐 Web Interface Files:")
    web_files = [
        ("templates/index.html", "Main dashboard"),
        ("static/css/style.css", "CSS stylesheet"),
        ("static/js/dashboard.js", "JavaScript functionality")
    ]
    
    for filepath, description in web_files:
        if not check_file_exists(filepath, description):
            all_good = False
    
    # Check Python dependencies
    print("\n📦 Python Dependencies:")
    dependencies = [
        ("cv2", "OpenCV"),
        ("numpy", "NumPy"),
        ("requests", "Requests"),
        ("flask", "Flask"),
        ("flask_cors", "Flask-CORS"),
        ("pandas", "Pandas"),
        ("PIL", "Pillow")
    ]
    
    for module, package in dependencies:
        if not check_import(module, package):
            all_good = False
    
    # Check optional dependencies
    print("\n🧠 AI Dependencies (Optional):")
    ai_dependencies = [
        ("tensorflow", "TensorFlow"),
        ("keras_facenet", "Keras FaceNet"),
        ("mtcnn", "MTCNN")
    ]
    
    ai_available = True
    for module, package in ai_dependencies:
        if not check_import(module, package):
            ai_available = False
    
    if not ai_available:
        print("⚠️  AI features may not work without these dependencies")
    
    # Check data files
    print("\n💾 Data Files:")
    embeddings_exists = check_file_exists("embeddings.pickle", "Face embeddings")
    
    if not embeddings_exists:
        print("ℹ️  Run 'python generate_embeddings.py' to create embeddings")
    
    # Check known videos
    known_videos_path = Path("known_videos")
    if known_videos_path.exists():
        video_files = list(known_videos_path.glob("*.mp4")) + list(known_videos_path.glob("*.avi")) + \
                     list(known_videos_path.glob("*.mov")) + list(known_videos_path.glob("*.mkv"))
        print(f"📹 Known student videos: {len(video_files)} found")
        for video in video_files[:5]:  # Show first 5
            print(f"   - {video.name}")
        if len(video_files) > 5:
            print(f"   ... and {len(video_files) - 5} more")
    
    # Final status
    print("\n" + "=" * 50)
    if all_good and ai_available:
        print("🎉 SYSTEM STATUS: ALL GOOD!")
        print("✅ Ready to start the attendance system")
        print("\n🚀 To start: python start_web_server.py")
    elif all_good:
        print("⚠️  SYSTEM STATUS: MOSTLY GOOD")
        print("✅ Basic functionality available")
        print("❌ AI features may be limited")
        print("\n💡 Install AI dependencies: pip install -r requirements.txt")
    else:
        print("❌ SYSTEM STATUS: ISSUES FOUND")
        print("🔧 Please fix the missing components above")
    
    return all_good

if __name__ == "__main__":
    main()
