# 🛡️ Intelligent Border Surveillance and Threat Detection System

A real-time AI-powered surveillance solution designed to enhance border security through intelligent threat detection, automated monitoring, and multi-zone command center visualization.

---

##  Project Overview

The **Intelligent Border Surveillance and Threat Detection System** is an academic mini project that utilizes **Artificial Intelligence**, **Computer Vision**, and **Web Technologies** to automate the monitoring of surveillance feeds and detect suspicious activities in real time.

The system continuously analyzes video streams to identify potential security threats such as perimeter breaches, unauthorized intrusions, violent activities, abnormal crowd behavior, suspicious loitering, and unauthorized vehicle movements. Upon detecting a threat, the system generates alerts, stores incident records, and provides visual feedback through an interactive command center dashboard.

This project demonstrates how modern AI technologies can assist security personnel by reducing manual monitoring efforts and improving response times.

---

##  Objectives

- Develop an intelligent surveillance system for border security applications.
- Detect suspicious activities automatically using computer vision techniques.
- Minimize human workload associated with continuous surveillance monitoring.
- Generate real-time alerts for security incidents.
- Maintain historical records of detected events for further analysis.
- Provide an intuitive dashboard for monitoring multiple surveillance zones simultaneously.

---

##  Key Features

###  Perimeter Breach Detection
- Detects unauthorized crossings of predefined border lines.
- Supports multiple perimeter zones.
- Identifies entry and exit directions.
- Prevents duplicate alerts using cooldown mechanisms.

###  Intrusion Detection
- Monitors restricted areas defined by security personnel.
- Triggers alerts whenever unauthorized access occurs.
- Visualizes intrusion zones directly on surveillance feeds.

###  Violence Detection
- Detects violent activities such as fights and physical altercations.
- Utilizes advanced image understanding techniques for scene analysis.
- Generates alerts with associated evidence snapshots.

### Vehicle Detection and Classification
- Identifies multiple categories of vehicles, including:
  - Cars
  - Trucks
  - Buses
  - Motorcycles
  - Boats
  - Airplanes
  - Helicopters
  - Trains
- Assigns threat levels based on predefined criteria.

### ⏱Litering Detection
- Identifies individuals remaining in a specific area for unusually long durations.
- Assists in recognizing suspicious behavior patterns.

###  Running Detection
- Monitors movement speed to identify sudden running behavior.
- Useful for detecting emergency situations or escape attempts.

###  Crowd Anomaly Detection
- Detects abnormal crowd formations and movements.
- Monitors:
  - Sudden gatherings
  - Rapid dispersals
  - Potential stampede situations

###  Multi-Camera Command Center
- Supports simultaneous monitoring of multiple surveillance feeds.
- Provides flexible dashboard layouts:
  - 1 × 1
  - 2 × 2
  - 3 × 3
  - 4 × 4
- Includes live threat notifications and zone statistics.

###  Automated Alert System
- Sends email notifications when critical events are detected.
- Attaches snapshots of detected incidents.
- Maintains cooldown intervals to avoid alert flooding.

###  Event Logging and Storage
- Stores detected incidents in a database.
- Preserves:
  - Event type
  - Detection time
  - Threat level
  - Confidence score
  - Associated evidence

---

##  System Architecture

```
Video Input
     │
     ▼
Frame Extraction
     │
     ▼
Object Detection (YOLO)
     │
     ▼
Object Tracking
     │
     ▼
Threat Analysis Modules
     │
     ├── Perimeter Breach Detection
     ├── Intrusion Detection
     ├── Violence Detection
     ├── Vehicle Classification
     ├── Loitering Detection
     ├── Running Detection
     └── Crowd Anomaly Detection
     │
     ▼
Alert Generation
     │
     ├── Email Notifications
     ├── Event Logging
     └── Dashboard Visualization
```

---

## 🛠️ Technologies Used

### Programming Language
- Python

### Artificial Intelligence & Computer Vision
- PyTorch
- YOLO (Ultralytics)
- CLIP

### Web Development
- Flask
- HTML
- CSS
- JavaScript

### Image and Video Processing
- OpenCV
- Pillow
- NumPy

### Database Management
- SQLite
- SQLAlchemy

### Additional Libraries
- SciPy
- PyYAML
- Werkzeug

---

##  Project Structure

```
Intelligent-Border-Surveillance-System/
│
├── app.py
├── model.py
├── settings.yaml
├── requirements.txt
├── README.md
│
├── detectors/
│   ├── yolo_detector.py
│   ├── violence_detector.py
│   ├── intrusion_detector.py
│   ├── loitering_detector.py
│   ├── running_detector.py
│   ├── crowd_detector.py
│   ├── perimeter_detector.py
│   └── vehicle_detector.py
│
├── tracking/
│   └── tracker.py
│
├── alerts/
│   └── email_alert.py
│
├── database/
│   ├── db.py
│   └── models.py
│
├── templates/
│   ├── index.html
│   ├── single_video.html
│   └── multi_camera.html
│
├── uploaded_videos/
├── snapshots/
└── data/
    └── surveillance.db
```

---

## ⚙️ Installation

### 1. Clone the Repository

```bash
git clone <repository-link>
cd Intelligent-Border-Surveillance-System
```

### 2. Create Virtual Environment

```bash
python -m venv venv
```

### 3. Activate Virtual Environment

#### Windows

```bash
venv\Scripts\activate
```

#### Linux / macOS

```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Running the Application

Start the Flask application using:

```bash
python app.py
```

Open your browser and navigate to:

```text
http://127.0.0.1:5000
```

---

## Usage

### Upload Surveillance Video

1. Open the dashboard.
2. Select a video file.
3. Start analysis.
4. Observe real-time detections and alerts.

### Live Camera Monitoring

1. Connect a webcam or surveillance stream.
2. Enable live monitoring.
3. Receive threat notifications automatically.

### Multi-Camera Monitoring

1. Open the command center interface.
2. Configure camera sources.
3. Monitor multiple zones simultaneously.

---

## Applications

- Border Security Monitoring
- Military Surveillance Systems
- Critical Infrastructure Protection
- Restricted Zone Monitoring
- Smart City Surveillance
- Transportation Hub Security
- Industrial Facility Monitoring

---

## Future Enhancements

- Drone-based surveillance integration.
- Face recognition for authorized personnel.
- Mobile application support.
- Cloud deployment capabilities.
- SMS and push notification alerts.
- Predictive analytics for threat forecasting.
- Integration with IoT security devices.

---

## Project Team

| S.No | Name | Role |
|-------|-------|-------|
| 1 | **P. Mahesh Kumar** | Group Leader |
| 2 | V. Chandu | Team Member |
| 3 | D. Ajay | Team Member |
| 4 | P. Sasi | Team Member |
| 5 | S. Sadik Vali | Team Member |

---

## 🎓 Academic Information

**Project Title:** Intelligent Border Surveillance and Threat Detection System

**Project Type:** Academic Mini Project

**Department:** Computer Science and Engineering (Artificial Intelligence & Machine Learning)

**Institution:** Annamacharya Institute of Technology and Sciences, Hyderabad

**Academic Year:** 2025–2026

---

## Acknowledgement

The project team expresses sincere gratitude to the faculty members and the Department of Computer Science and Engineering for their valuable guidance and continuous support throughout the development of this project.

We also acknowledge the contributions of the open-source community, whose tools and libraries played a significant role in making this project possible.

---

## License

This project has been developed solely for **academic and educational purposes**. Commercial use or redistribution should only be carried out with appropriate permissions from the project team.

---

### "Enhancing Border Security Through Intelligent Surveillance and Artificial Intelligence."