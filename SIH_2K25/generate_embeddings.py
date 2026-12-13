import os
import cv2
import pickle
import numpy as np
from pathlib import Path
from keras_facenet import FaceNet
from mtcnn.mtcnn import MTCNN

# Import database models
from models import db, Student
from database import create_app

# Paths
KNOWN_VIDEOS_DIR = Path(os.getcwd()) / "known_videos"

# Models
embedder = FaceNet()
detector = MTCNN()

print("🎥 Generating embeddings from videos...")

# Initialize database
app = create_app()

with app.app_context():
    for filename in os.listdir(KNOWN_VIDEOS_DIR):
        if filename.lower().endswith((".mp4", ".avi", ".mov", ".mkv")):
            person_name = os.path.splitext(filename)[0]
            video_path = str(KNOWN_VIDEOS_DIR / filename)

            cap = cv2.VideoCapture(video_path)
            frame_count = 0
            face_embeddings = []

            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                frame_count += 1
                # Sample every 10th frame
                if frame_count % 10 != 0:
                    continue

                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                results = detector.detect_faces(rgb)

                if not results:
                    continue

                x, y, w, h = results[0]['box']
                x, y = max(0, x), max(0, y)
                face = rgb[y:y+h, x:x+w]

                try:
                    face = cv2.resize(face, (160, 160))
                    embedding = embedder.embeddings([face])[0]
                    embedding = embedding / np.linalg.norm(embedding)
                    face_embeddings.append(embedding)
                except Exception as e:
                    print(f"⚠️ Error processing frame in {filename}: {e}")

            cap.release()

            if face_embeddings:
                avg_embedding = np.mean(face_embeddings, axis=0)

                # Check if student already exists
                student = Student.query.filter_by(name=person_name).first()
                if not student:
                    student = Student(name=person_name)
                    print(f"✅ Created new student: {person_name}")
                else:
                    print(f"✅ Updated student: {person_name}")

                # Save embedding to database
                student.set_embedding(avg_embedding)
                student.training_video_path = video_path
                student.embedding_quality_score = len(face_embeddings) / 10.0  # Simple quality metric

                db.session.add(student)
                db.session.commit()

                print(f"✅ Processed {person_name} with {len(face_embeddings)} embeddings")
            else:
                print(f"❌ No valid face found in {filename}")

    print("✅ All embeddings saved to database!")
