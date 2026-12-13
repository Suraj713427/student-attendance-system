# main.py - Student Attendance System (Name + Time only in CSV)
import os
import cv2
import pickle
import numpy as np
import requests
import csv
from pathlib import Path
from datetime import datetime, timedelta
from keras_facenet import FaceNet
from mtcnn.mtcnn import MTCNN

# ================= CONFIG ======================
PROJECT_ROOT = Path(os.getcwd())  # Use current working directory
EMBEDDINGS_FILE = PROJECT_ROOT / "embeddings.pickle"
KNOWN_FACES_DIR = PROJECT_ROOT / "known_videos"
UNKNOWN_FACES_DIR = PROJECT_ROOT / "unknown_faces"
RECOGNIZED_FACES_DIR = PROJECT_ROOT / "recognized_faces"

UNKNOWN_FACES_DIR.mkdir(parents=True, exist_ok=True)
RECOGNIZED_FACES_DIR.mkdir(parents=True, exist_ok=True)

BOT_TOKEN = '7952627196:AAGqlheIjQ3NcBOXsmoTk-94vNLhziHKywA'
USER_ID = '1846852657'

# Time limits
KNOWN_ALERT_INTERVAL = timedelta(hours=1)
UNKNOWN_ALERT_INTERVAL = timedelta(seconds=10)

print("🚀 Starting Student Attendance System")

# ================= CAMERA SETUP =================
def find_working_camera(max_index=3):
    for i in range(max_index + 1):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            # 🔥 Set Full HD resolution for better long-distance detection
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
            print(f"✅ Found camera at index {i}")
            return cap
        cap.release()
    raise RuntimeError("❌ No camera found")

cap = find_working_camera()

# MTCNN (default, we’ll manually filter face size later)
embedder = FaceNet()
detector = MTCNN()

# ================= LOAD KNOWN EMBEDDINGS =================
try:
    with open(EMBEDDINGS_FILE, "rb") as f:
        known_faces = pickle.load(f)
    print(f"✅ Loaded embeddings for {len(known_faces)} students.")
except Exception as e:
    print(f"❌ Failed to load embeddings: {e}")
    exit()

# ================= COSINE SIMILARITY =================
def cosine_similarity(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

# ================= TELEGRAM ALERT =================
def send_telegram_alert(image_path, caption):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto"
    with open(image_path, 'rb') as photo:
        response = requests.post(url, data={
            'chat_id': USER_ID,
            'caption': caption
        }, files={'photo': photo})
        if response.status_code == 200:
            print("📤 Telegram alert sent.")
        else:
            print("⚠️ Telegram failed:", response.text)

# ================= ATTENDANCE =================
def get_attendance_file():
    today = datetime.now().strftime("%Y-%m-%d")
    return PROJECT_ROOT / f"attendance_{today}.csv"

def mark_attendance(name):
    ATTENDANCE_FILE = get_attendance_file()
    now = datetime.now()
    time_str = now.strftime("%H:%M:%S")  # Only Time column
    file_exists = ATTENDANCE_FILE.exists()
    with open(ATTENDANCE_FILE, "a", newline='') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["Name", "Time"])
        writer.writerow([name, time_str])
    print(f"📝 Attendance marked for {name} at {time_str}")

# ================= STATE TRACKING =================
last_known_alert = {}  # name: datetime of last alert
last_unknown_alert = datetime.min
known_marked = set()   # Keep track of students already saved in this session

# ================= MAIN LOOP =================
print("🟢 Running face recognition. Press 'q' to exit.")
while True:
    ret, frame = cap.read()
    if not ret:
        break

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    faces = detector.detect_faces(rgb)

    unknown_detected = False

    for face in faces:
        x, y, w, h = face['box']
        x, y = max(0, x), max(0, y)
        face_crop = rgb[y:y+h, x:x+w]

        try:
            # 🔥 Lowered min face size (for 25-30 feet detection)
            if face_crop.shape[0] < 20 or face_crop.shape[1] < 20:
                continue
            resized_face = cv2.resize(face_crop, (160, 160))
            embedding = embedder.embeddings([resized_face])[0]
            embedding = embedding / np.linalg.norm(embedding)
        except Exception as e:
            print(f"❌ Error processing face: {e}")
            continue

        label = "Unknown"
        max_sim = 0.0

        for name, known_emb in known_faces.items():
            sim = cosine_similarity(embedding, known_emb)
            if sim > 0.6 and sim > max_sim:
                label = f"{name} ({sim*100:.2f}%)"
                max_sim = sim

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        if label == "Unknown":
            unknown_detected = True
            if datetime.now() - last_unknown_alert > UNKNOWN_ALERT_INTERVAL:
                unknown_path = UNKNOWN_FACES_DIR / f"unknown_{timestamp}.jpg"
                cv2.imwrite(str(unknown_path), frame)
                send_telegram_alert(str(unknown_path), "⚠️ Unknown person detected!")
                print(f"🖼️ Unknown face saved: {unknown_path}")
                last_unknown_alert = datetime.now()

        else:
            student_name = label.split()[0]

            if student_name not in known_marked:
                student_face_dir = RECOGNIZED_FACES_DIR / student_name
                student_face_dir.mkdir(parents=True, exist_ok=True)
                student_face_path = student_face_dir / f"{timestamp}.jpg"
                cv2.imwrite(str(student_face_path), frame)
                print(f"🖼️ Recognized face saved: {student_face_path}")
                mark_attendance(student_name)
                known_marked.add(student_name)

            if student_name not in last_known_alert or datetime.now() - last_known_alert[student_name] > KNOWN_ALERT_INTERVAL:
                student_face_dir = RECOGNIZED_FACES_DIR / student_name
                student_face_path = student_face_dir / f"{timestamp}.jpg"
                cv2.imwrite(str(student_face_path), frame)
                send_telegram_alert(str(student_face_path), f"✅ {label} present!")
                last_known_alert[student_name] = datetime.now()

        color = (0, 255, 0) if label != "Unknown" else (0, 0, 255)
        cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
        cv2.putText(frame, label, (x, y-10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    cv2.imshow("Student Attendance", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        print("👋 Exiting...")
        break

cap.release()
cv2.destroyAllWindows()
