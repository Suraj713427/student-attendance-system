#!/usr/bin/env python3
"""
Setup script for database migration
Run this to initialize the database and migrate existing data
"""

import os
import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, os.getcwd())

def main():
    print("🔄 Setting up database for Student Attendance System")
    print("=" * 60)

    # Step 1: Install new requirements
    print("📦 Installing database dependencies...")
    os.system("pip install -r requirements.txt")

    # Step 2: Initialize database
    print("\n🗄️  Initializing database...")
    from database import init_database
    init_database()

    # Step 3: Generate embeddings in database
    print("\n🧠 Generating embeddings in database...")
    os.system("python generate_embeddings.py")

    # Step 4: Backup old files (optional)
    print("\n💾 Backing up old data files...")
    backup_dir = Path("backup_old_data")
    backup_dir.mkdir(exist_ok=True)

    old_files = [
        "embeddings.pickle",
        "attendance_2025-08-30.csv",
        "attendance_2025-08-31.csv",
        "attendance_2025-09-01.csv",
        "attendance_2025-09-02.csv",
        "attendance_2025-09-03.csv",
        "attendance_2025-09-04.csv",
        "attendance_2025-09-05.csv",
        "attendance_2025-09-06.csv",
        "attendance_2025-12-28.csv"
    ]

    for file in old_files:
        if Path(file).exists():
            os.rename(file, backup_dir / file)
            print(f"  ✅ Moved {file} to backup/")

    print("\n✅ Database setup complete!")
    print("\n🚀 You can now run:")
    print("   python start_web_server.py")
    print("\n📊 Your data is now stored securely in SQL database!")
    print("   - Student embeddings: students table")
    print("   - Attendance records: attendance table")
    print("   - Face images: face_images table")
    print("   - System settings: system_settings table")

if __name__ == "__main__":
    main()