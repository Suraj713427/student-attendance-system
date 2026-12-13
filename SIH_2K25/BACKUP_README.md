# Daily Backup System for Student Attendance System

This system automatically creates comprehensive backups of attendance data, student records, and system information on a daily basis.

## 📁 Backup Structure

```
backups/
├── backup_2025-12-27/           # Daily backup folder
│   ├── attendance_2025-12-27.csv    # Attendance records
│   ├── students.csv                 # Student information
│   ├── face_images_2025-12-27.csv   # Face image metadata
│   ├── system_stats.json           # System statistics
│   ├── database_backup.json        # Complete JSON database dump
│   ├── database_backup.sql         # Complete SQL database dump
│   └── BACKUP_SUMMARY.txt          # Human-readable summary
└── backup_2025-12-27.zip        # Compressed backup
```

## 📦 **New Backup Files Added**

### **1. `database_backup.json` - Complete JSON Database Dump**
- **Purpose**: Full database export in JSON format
- **Contents**: All students, attendance records, and face images with complete data
- **Use Case**: Data analysis, migration, or programmatic access
- **Format**: Structured JSON with metadata and all relationships

### **2. `database_backup.sql` - Complete SQL Database Dump**
- **Purpose**: Database restoration and migration
- **Contents**: All INSERT statements to recreate the entire database
- **Use Case**: Complete database restoration, migration to new systems
- **Format**: SQLite-compatible SQL with proper data types and relationships

## 🔄 **Backup Contents**

### Attendance Data (`attendance_YYYY-MM-DD.csv`)
- Student name, roll number, email
- Check-in/check-out times
- Attendance status (present/late/absent)
- Recognition confidence score
- Classroom and subject information

### Student Records (`students.csv`)
- Student ID, name, roll number
- Contact information
- Training video path
- Face embedding quality score

### Face Images (`face_images_YYYY-MM-DD.csv`)
- Image metadata for all captured faces
- Recognition status (recognized/unknown)
- Face coordinates and confidence scores

### System Statistics (`system_stats.json`)
- Total students and attendance records
- Attendance rates and statistics
- System performance metrics

### Complete JSON Backup (`database_backup.json`)
```json
{
  "backup_info": {
    "created_at": "2025-12-28 01:10:46",
    "database_version": "1.0",
    "backup_type": "complete_database_json"
  },
  "students": [...],
  "attendances": [...],
  "face_images": [...]
}
```

### Complete SQL Backup (`database_backup.sql`)
```sql
-- Student Attendance System Database Backup
-- Created: 2025-12-28 01:10:46
-- This file can be used to restore the database

BEGIN TRANSACTION;

INSERT INTO students (...) VALUES (...);
INSERT INTO attendance (...) VALUES (...);
INSERT INTO face_images (...) VALUES (...);

COMMIT;
```

## 🚀 How to Use

### Option 1: Manual Backup (Recommended for Testing)

Run the backup script manually:

```bash
# Using Python script
python daily_backup.py

# Using batch file (Windows)
daily_backup.bat

# Using PowerShell script
.\daily_backup.ps1
```

### Option 2: Web Interface Backup

Access the web interface at http://localhost:5000 and use the backup endpoints:

```javascript
// Create backup for yesterday
GET /api/backup/create

// Create backup for specific date
GET /api/backup/create?date=2025-12-25

// List all backups
GET /api/backup/list

// Clean up old backups (keep last 30 days)
GET /api/backup/cleanup?days=30
```

### Option 3: Automated Daily Backup (Production)

#### Windows Task Scheduler

1. **Run the setup script as Administrator:**
   ```powershell
   .\setup_backup_schedule.ps1
   ```

2. **Manual Task Scheduler Setup:**
   - Open Task Scheduler (`taskschd.msc`)
   - Create new task: "Student Attendance System - Daily Backup"
   - Trigger: Daily at 11:00 PM
   - Action: Start program `powershell.exe`
   - Arguments: `-ExecutionPolicy Bypass -File "D:\SIH\SIH_2K25\daily_backup.ps1"`
   - Run with highest privileges

#### Linux/macOS (using cron)

Add to crontab (`crontab -e`):

```bash
# Run backup daily at 11 PM
0 23 * * * cd /path/to/project && python daily_backup.py
```

## 📊 Backup Contents

### Attendance Data (`attendance_YYYY-MM-DD.csv`)
- Student name, roll number, email
- Check-in/check-out times
- Attendance status (present/late/absent)
- Recognition confidence score
- Classroom and subject information

### Student Records (`students.csv`)
- Student ID, name, roll number
- Contact information
- Training video path
- Face embedding quality score

### Face Images (`face_images_YYYY-MM-DD.csv`)
- Image metadata for all captured faces
- Recognition status (recognized/unknown)
- Face coordinates and confidence scores

### System Statistics (`system_stats.json`)
- Total students and attendance records
- Attendance rates and statistics
- System performance metrics

## 🔧 Configuration

### Backup Retention
By default, backups are kept for 30 days. Modify in the scripts:

```python
# In daily_backup.py
backup_system.cleanup_old_backups(days_to_keep=30)
```

### Backup Time
Change the scheduled time in `setup_backup_schedule.ps1`:

```powershell
$Time = "23:00"  # 11:00 PM
```

## 📈 Monitoring Backups

### Check Backup Status
```bash
# List all backups
python -c "from daily_backup import AttendanceBackup; b=AttendanceBackup(); print([str(x) for x in b.backup_root.glob('backup_*')])"
```

### Verify Backup Integrity
```bash
# Check if backup files exist
ls backups/backup_*/BACKUP_SUMMARY.txt
```

## 🛠️ Troubleshooting

### Backup Fails
1. Check database connectivity
2. Ensure write permissions to `backups/` folder
3. Verify Python environment has required packages

### Scheduled Task Not Running
1. Check Task Scheduler logs
2. Ensure PowerShell execution policy allows scripts
3. Verify file paths in scheduled task

### Large Backup Sizes
- Face images can make backups large
- Consider excluding image data for long-term archives
- Use compression (automatically enabled)

## � **Database Restoration**

### **Restore from SQL Backup**
```bash
# 1. Stop the web application
# 2. Backup current database (optional)
cp attendance_system.db attendance_system.db.backup

# 3. Restore from SQL dump
sqlite3 attendance_system.db < database_backup.sql

# 4. Restart the web application
python web_app.py
```

### **Restore from JSON Backup**
```python
import json
from models import db, create_app

# Load JSON backup
with open('database_backup.json', 'r') as f:
    backup_data = json.load(f)

# Restore data (implement restoration logic as needed)
app = create_app()
with app.app_context():
    # Add restoration logic here
    pass
```

## �🔒 Security Notes

- Backups contain sensitive student data
- Store backup files in secure locations
- Consider encrypting backups for production use
- Regular backup verification is recommended

## 📞 Support

For issues with the backup system:
1. Check the `BACKUP_SUMMARY.txt` file for error details
2. Verify database connectivity
3. Ensure sufficient disk space for backups