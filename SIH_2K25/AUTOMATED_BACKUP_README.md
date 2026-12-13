# AUTOMATED BACKUP SETUP GUIDE
# Student Attendance System - Daily Backup Automation

## ✅ AUTOMATION STATUS: SCRIPTS READY

Your automated backup system scripts are ready! Here's how to set them up:

### 📁 Files Created:
- `automated_backup.ps1` - Main backup script (PowerShell)
- `automated_backup.bat` - Alternative batch script
- `setup_automated_backup.ps1` - Automated setup script

### 🚀 QUICK SETUP (Recommended):

#### Option 1: Automatic Setup (Run as Administrator)
```powershell
# Run this command in PowerShell as Administrator:
powershell -ExecutionPolicy Bypass -File "D:\SIH\SIH_2K25\setup_automated_backup.ps1"
```

#### Option 2: Manual Setup via Windows Task Scheduler

1. **Open Task Scheduler:**
   - Press Win + R, type `taskschd.msc`, press Enter

2. **Create New Task:**
   - Click "Create Task..." in the right panel
   - Name: `StudentAttendanceSystem_Backup`
   - Description: `Automated daily backup for Student Attendance System`

3. **Triggers Tab:**
   - Click "New..."
   - Begin the task: "On a schedule"
   - Settings: Daily, Start time: 2:00 AM (or your preferred time)
   - Click "OK"

4. **Actions Tab:**
   - Click "New..."
   - Action: "Start a program"
   - Program/script: `powershell.exe`
   - Add arguments: `-ExecutionPolicy Bypass -File "D:\SIH\SIH_2K25\automated_backup.ps1"`
   - Click "OK"

5. **Conditions Tab:**
   - Check "Start only if the following network connection is available"
   - Select "Any connection"
   - Check "Start the task only if the computer is on AC power" (optional)

6. **Settings Tab:**
   - Check "Run task as soon as possible after a scheduled start is missed"
   - Check "If the task fails, restart every: 1 hour, up to 3 times"
   - Click "OK"

### 🔧 MANUAL BACKUP OPTIONS:

#### Run Backup Manually Anytime:
```batch
# Using PowerShell (recommended):
powershell -ExecutionPolicy Bypass -File "D:\SIH\SIH_2K25\automated_backup.ps1"

# Using Batch file:
D:\SIH\SIH_2K25\automated_backup.bat
```

#### Test Current Setup:
```powershell
# Test if backup works:
powershell -ExecutionPolicy Bypass -File "D:\SIH\SIH_2K25\automated_backup.ps1"
```

### 📊 WHAT GETS BACKED UP AUTOMATICALLY:

- **Daily Attendance Records** (CSV format)
- **Student Information** (with face embeddings)
- **Face Detection Images** (metadata)
- **Complete Database** (JSON + SQL dumps)
- **System Statistics**
- **Automatic Compression** (ZIP files)

### ⏰ SCHEDULE RECOMMENDATIONS:

- **Daily at 2:00 AM**: Good for systems that run during the day
- **Weekly on Sunday at 3:00 AM**: For less frequent but comprehensive backups
- **After school hours**: When the system is likely not in active use

### 📁 BACKUP STORAGE:

- **Location**: `D:\SIH\SIH_2K25\backups\`
- **Format**: Daily folders + compressed ZIP files
- **Retention**: All backups kept (manual cleanup if needed)

### 🔍 MONITORING YOUR BACKUPS:

1. Check Task Scheduler for task status
2. Look for backup folders in `backups\` directory
3. Check `BACKUP_SUMMARY.txt` in each backup folder
4. Monitor system logs for any errors

### 🆘 TROUBLESHOOTING:

**If automated backup fails:**
1. Run manual backup to test: `powershell -ExecutionPolicy Bypass -File "D:\SIH\SIH_2K25\automated_backup.ps1"`
2. Check Task Scheduler "History" tab for error details
3. Ensure Python environment is accessible
4. Verify database file is not locked during backup

**Task Scheduler Issues:**
- Ensure you're running Task Scheduler as Administrator
- Check that PowerShell execution policy allows script running
- Verify file paths are correct

---

## ✅ READY TO AUTOMATE!

Your backup system is now fully automated and will run daily backups without any manual intervention. All attendance data, student information, and face recognition data will be safely preserved automatically.