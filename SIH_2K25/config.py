#!/usr/bin/env python3
"""
Configuration file for Student Attendance System
Centralized configuration management
"""

import os
from pathlib import Path
from datetime import timedelta

# ================= PROJECT PATHS ======================
PROJECT_ROOT = Path(os.getcwd())
EMBEDDINGS_FILE = PROJECT_ROOT / "embeddings.pickle"
KNOWN_FACES_DIR = PROJECT_ROOT / "known_videos"
UNKNOWN_FACES_DIR = PROJECT_ROOT / "unknown_faces"
RECOGNIZED_FACES_DIR = PROJECT_ROOT / "recognized_faces"

# Ensure directories exist
UNKNOWN_FACES_DIR.mkdir(parents=True, exist_ok=True)
RECOGNIZED_FACES_DIR.mkdir(parents=True, exist_ok=True)

# ================= CAMERA SETTINGS ======================
# Camera resolution (adjust based on your camera capabilities)
CAMERA_WIDTH = 1920
CAMERA_HEIGHT = 1080

# Face detection settings
MIN_FACE_SIZE = 20  # Minimum face size in pixels (lowered for distance detection)
FACE_RESIZE_TARGET = (160, 160)  # Target size for face embeddings

# ================= RECOGNITION SETTINGS ======================
# Similarity threshold for face recognition (0.0 to 1.0)
# Higher values = more strict matching
SIMILARITY_THRESHOLD = 0.6

# Alert intervals
KNOWN_ALERT_INTERVAL = timedelta(hours=1)    # How often to alert for known faces
UNKNOWN_ALERT_INTERVAL = timedelta(seconds=10)  # How often to alert for unknown faces

# ================= TELEGRAM SETTINGS ======================
# Telegram bot configuration (replace with your own)
BOT_TOKEN = '7952627196:AAGqlheIjQ3NcBOXsmoTk-94vNLhziHKywA'
USER_ID = '1846852657'

# Enable/disable Telegram notifications
TELEGRAM_ENABLED = True

# ================= WEB SERVER SETTINGS ======================
# Flask web server configuration
WEB_HOST = '0.0.0.0'  # Listen on all interfaces
WEB_PORT = 5000
WEB_DEBUG = True  # Set to False in production

# Auto-refresh interval for web dashboard (in milliseconds)
DASHBOARD_REFRESH_INTERVAL = 30000  # 30 seconds

# ================= VIDEO PROCESSING SETTINGS ======================
# Frame sampling rate for embedding generation
FRAME_SAMPLE_RATE = 10  # Process every Nth frame

# Supported video formats
SUPPORTED_VIDEO_FORMATS = ['.mp4', '.avi', '.mov', '.mkv']

# ================= ATTENDANCE SETTINGS ======================
# CSV file format
ATTENDANCE_DATE_FORMAT = "%Y-%m-%d"
ATTENDANCE_TIME_FORMAT = "%H:%M:%S"

# Maximum number of images to show in gallery
MAX_GALLERY_IMAGES = 50

# ================= SYSTEM SETTINGS ======================
# Enable/disable features
ENABLE_FACE_DETECTION = True
ENABLE_ATTENDANCE_LOGGING = True
ENABLE_IMAGE_SAVING = True

# Performance settings
MAX_CAMERA_INDEX = 3  # Maximum camera index to try

# ================= VALIDATION FUNCTIONS ======================
def validate_config():
    """Validate configuration settings"""
    errors = []
    
    # Check paths
    if not KNOWN_FACES_DIR.exists():
        errors.append(f"Known faces directory does not exist: {KNOWN_FACES_DIR}")
    
    # Check similarity threshold
    if not 0.0 <= SIMILARITY_THRESHOLD <= 1.0:
        errors.append(f"Similarity threshold must be between 0.0 and 1.0, got: {SIMILARITY_THRESHOLD}")
    
    # Check camera settings
    if CAMERA_WIDTH <= 0 or CAMERA_HEIGHT <= 0:
        errors.append("Camera dimensions must be positive")
    
    # Check web server settings
    if not 1 <= WEB_PORT <= 65535:
        errors.append(f"Web port must be between 1 and 65535, got: {WEB_PORT}")
    
    return errors

def get_config_summary():
    """Get a summary of current configuration"""
    return {
        'project_root': str(PROJECT_ROOT),
        'camera_resolution': f"{CAMERA_WIDTH}x{CAMERA_HEIGHT}",
        'similarity_threshold': SIMILARITY_THRESHOLD,
        'web_server': f"{WEB_HOST}:{WEB_PORT}",
        'telegram_enabled': TELEGRAM_ENABLED,
        'known_students': len(list(KNOWN_FACES_DIR.glob("*"))) if KNOWN_FACES_DIR.exists() else 0,
        'has_embeddings': EMBEDDINGS_FILE.exists()
    }

# ================= ENVIRONMENT OVERRIDES ======================
# Allow overriding settings via environment variables
if os.getenv('ATTENDANCE_SIMILARITY_THRESHOLD'):
    try:
        SIMILARITY_THRESHOLD = float(os.getenv('ATTENDANCE_SIMILARITY_THRESHOLD'))
    except ValueError:
        print("Warning: Invalid ATTENDANCE_SIMILARITY_THRESHOLD environment variable")

if os.getenv('ATTENDANCE_WEB_PORT'):
    try:
        WEB_PORT = int(os.getenv('ATTENDANCE_WEB_PORT'))
    except ValueError:
        print("Warning: Invalid ATTENDANCE_WEB_PORT environment variable")

if os.getenv('ATTENDANCE_TELEGRAM_TOKEN'):
    BOT_TOKEN = os.getenv('ATTENDANCE_TELEGRAM_TOKEN')

if os.getenv('ATTENDANCE_TELEGRAM_USER'):
    USER_ID = os.getenv('ATTENDANCE_TELEGRAM_USER')

# Disable debug in production
if os.getenv('FLASK_ENV') == 'production':
    WEB_DEBUG = False

# ================= EXPORT ALL SETTINGS ======================
__all__ = [
    'PROJECT_ROOT', 'EMBEDDINGS_FILE', 'KNOWN_FACES_DIR', 'UNKNOWN_FACES_DIR', 'RECOGNIZED_FACES_DIR',
    'CAMERA_WIDTH', 'CAMERA_HEIGHT', 'MIN_FACE_SIZE', 'FACE_RESIZE_TARGET',
    'SIMILARITY_THRESHOLD', 'KNOWN_ALERT_INTERVAL', 'UNKNOWN_ALERT_INTERVAL',
    'BOT_TOKEN', 'USER_ID', 'TELEGRAM_ENABLED',
    'WEB_HOST', 'WEB_PORT', 'WEB_DEBUG', 'DASHBOARD_REFRESH_INTERVAL',
    'FRAME_SAMPLE_RATE', 'SUPPORTED_VIDEO_FORMATS',
    'ATTENDANCE_DATE_FORMAT', 'ATTENDANCE_TIME_FORMAT', 'MAX_GALLERY_IMAGES',
    'ENABLE_FACE_DETECTION', 'ENABLE_ATTENDANCE_LOGGING', 'ENABLE_IMAGE_SAVING', 'MAX_CAMERA_INDEX',
    'validate_config', 'get_config_summary'
]
