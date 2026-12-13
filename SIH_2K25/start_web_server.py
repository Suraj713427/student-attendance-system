#!/usr/bin/env python3
"""
Startup script for the Student Attendance System Web Interface
This script ensures all dependencies are available and starts the web server
"""

import os
import sys
import subprocess
import importlib
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 7):
        print("❌ Python 3.7 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True

def check_dependencies():
    """Check if all required packages are installed"""
    required_packages = [
        'cv2', 'numpy', 'requests', 'keras_facenet',
        'mtcnn', 'tensorflow', 'flask', 'flask_cors',
        'PIL', 'pandas', 'flask_sqlalchemy'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'cv2':
                import cv2
            elif package == 'PIL':
                import PIL
            elif package == 'flask_cors':
                import flask_cors
            else:
                importlib.import_module(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package}")
            missing_packages.append(package)
    
    return missing_packages

def install_dependencies():
    """Install missing dependencies"""
    print("\n🔧 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        return False

def check_project_structure():
    """Check if all required directories and files exist"""
    required_dirs = ['templates', 'static', 'static/css', 'static/js', 'known_videos']
    required_files = ['web_app.py', 'templates/index.html', 'static/css/style.css', 'static/js/dashboard.js']
    
    missing_items = []
    
    for directory in required_dirs:
        if not os.path.exists(directory):
            missing_items.append(f"Directory: {directory}")
        else:
            print(f"✅ Directory: {directory}")
    
    for file in required_files:
        if not os.path.exists(file):
            missing_items.append(f"File: {file}")
        else:
            print(f"✅ File: {file}")
    
    return missing_items

def check_embeddings():
    """Check if embeddings file exists"""
    embeddings_file = Path("embeddings.pickle")
    if embeddings_file.exists():
        print("✅ Embeddings file found")
        return True
    else:
        print("⚠️  Embeddings file not found")
        print("   Run 'python generate_embeddings.py' first to create embeddings from known videos")
        return False

def start_web_server():
    """Start the Flask web server"""
    print("\n🚀 Starting Student Attendance Web Interface...")
    print("📋 Web interface will be available at: http://localhost:5000")
    print("🔄 Press Ctrl+C to stop the server")
    
    try:
        os.system("python web_app.py")
    except KeyboardInterrupt:
        print("\n👋 Server stopped")

def main():
    """Main startup function"""
    print("=" * 60)
    print("🎓 Student Attendance System - Web Interface Startup")
    print("=" * 60)
    
    # Check Python version
    if not check_python_version():
        return False
    
    print("\n📦 Checking dependencies...")
    missing_packages = check_dependencies()
    
    if missing_packages:
        print(f"\n❌ Missing packages: {', '.join(missing_packages)}")
        
        if os.path.exists('requirements.txt'):
            response = input("\n🤔 Would you like to install missing packages? (y/n): ").lower()
            if response == 'y':
                if not install_dependencies():
                    return False
                # Re-check dependencies
                missing_packages = check_dependencies()
                if missing_packages:
                    print(f"❌ Still missing: {', '.join(missing_packages)}")
                    return False
            else:
                print("❌ Cannot start without required dependencies")
                return False
        else:
            print("❌ requirements.txt not found. Please install dependencies manually.")
            return False
    
    print("\n📁 Checking project structure...")
    missing_items = check_project_structure()
    
    if missing_items:
        print(f"\n❌ Missing items:")
        for item in missing_items:
            print(f"   - {item}")
        return False
    
    print("\n🧠 Checking embeddings...")
    has_embeddings = check_embeddings()

    if not has_embeddings:
        response = input("\n🤔 Would you like to generate embeddings now? (y/n): ").lower()
        if response == 'y':
            print("🔄 Generating embeddings...")
            try:
                subprocess.check_call([sys.executable, 'generate_embeddings.py'])
                print("✅ Embeddings generated successfully")
            except subprocess.CalledProcessError:
                print("❌ Failed to generate embeddings")
                print("   Please run 'python generate_embeddings.py' manually")
        else:
            print("⚠️  Starting without embeddings - limited functionality")

    print("\n🗄️  Checking database...")
    try:
        from database import create_app
        app = create_app()
        with app.app_context():
            from models import Student
            student_count = Student.query.count()
            print(f"✅ Database ready - {student_count} students registered")
    except Exception as e:
        print(f"❌ Database error: {e}")
        print("   Run 'python setup_database.py' to initialize database")
        return False

    print("\n✅ All checks passed!")
    start_web_server()
    return True

if __name__ == "__main__":
    main()
