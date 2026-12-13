**Automated Student Attendance Monitoring & Analytics System**

A real-time, AI-powered facial recognition attendance system built with **Python**, **MTCNN**, **FaceNet**, **OpenCV**, **Flask**, and **SQLite**, featuring live multi-student recognition, an interactive web dashboard, automated backups, and instant **Telegram** notifications.

---

**Key Features**

* **Real-Time Multi-Student Recognition:** Uses MTCNN for face detection and FaceNet for 512-dimensional face embeddings with cosine similarity matching.
* **Web Dashboard & Live Feed:** Flask-based interface displaying live camera streaming, attendance statistics, student analytics, and recognized and unknown face galleries.
* **Automated Attendance Logging:** Marks attendance automatically with duplicate-entry prevention, SQLite persistence, and daily CSV exports (`attendance_YYYY-MM-DD.csv`).
* **Telegram Alerts:** Sends real-time notifications with captured images for unknown face detections and attendance updates.
* **Automated Backups:** Includes scheduled backup scripts (Python, Batch, and PowerShell) exporting SQL, JSON, and CSV snapshots.

---

**System Pipeline**

* **Input:** Live camera feed captures classroom video frames.
* **Detection:** MTCNN locates and aligns faces in real time.
* **Recognition:** FaceNet extracts 512-dimensional embeddings and matches them using cosine similarity.
* **Output:**
  * Displays live feed and analytics on the Flask Web Dashboard.
  * Saves records to the SQLite database, daily CSV logs, and automated backups.
  * Sends instant unknown-face image alerts via the Telegram Bot API.

---

**Project Structure**

* **SIH_2K25** (Main project directory)
  * `main.py` — Core facial recognition pipeline
  * `web_app.py` — Flask web server and REST API
  * `start_web_server.py` — Automated setup and launch script
  * `generate_embeddings.py` — Extracts FaceNet embeddings from student videos
  * `config.py` — Camera, threshold, and alert settings
  * `models.py` — SQLAlchemy ORM models
  * `database.py` — Database manager and query utilities
  * `daily_backup.py` — Automated database and CSV backup utility
  * `templates` — Web dashboard HTML templates
  * `static` — CSS styles and JavaScript files
  * `requirements.txt` — Python dependencies
* `.gitignore` — Excludes virtual environments, videos, databases, and private keys

---

**Quick Start**

* **Step 1: Clone the Repository**
  ```bash
  git clone [https://github.com/Suraj713427/student-attendance-system.git](https://github.com/Suraj713427/student-attendance-system.git)
  cd student-attendance-system
  cd SIH_2K25
