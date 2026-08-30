# 🔥 Firefly — Smart Fire Evacuation & Emergency Response System

> **Firefly** is a smart fire-emergency system designed to detect hazards, locate users, map the environment, identify safer evacuation paths, and alert emergency responders.

## 🖼️ System Architecture

![Firefly System Architecture](firefly_architecture.jpeg)

The diagram above shows the overall Firefly architecture, including the Arduino sensor layer, Raspberry Pi, camera, machine-learning layer, alerts, navigation, personal software, and responder software.

## 🎯 Project Objective

The main goal of Firefly is to reduce the time taken to detect a fire-related emergency and guide people toward safer evacuation routes.

The system combines:

- Environmental sensors
- Arduino
- Raspberry Pi
- Camera-based detection and mapping
- Machine learning
- Navigation/pathfinding
- Personal-user software
- Responder software

## 🧠 System Architecture

### 1. Sensor Layer

The Arduino receives data from multiple sensors:

| Detection | Sensor |
|---|---|
| Smoke | MQ-2 / MQ-135 |
| Temperature | DS18B20 / DHT22 |
| Gas | MQ-7 / MQ-135 / MQ-6 |
| Shock | KY-038 |
| Motion | HC-SR501 |

### 2. Raspberry Pi

The Raspberry Pi acts as an important processing and communication layer.

It receives information from the Arduino and works with the camera, simulator, navigation system, and machine-learning component.

### 3. Camera & Mapping

The camera is used for environmental observation.

The system can detect and map the surrounding environment and use the generated information for navigation.

### 4. Machine Learning

The machine-learning component processes available information and helps classify the emergency condition.

The system can generate different alert levels:

- 🟢 **Clear**
- 🟡 **Warning Alert**
- 🔴 **Danger Alert**

### 5. Navigation & Evacuation

The navigation component uses the mapped environment to help determine an evacuation route.

The intended flow is:

1. Locate the user.
2. Detect and map the environment.
3. Detect hazardous conditions.
4. Determine a safer route.
5. Guide the user toward evacuation.

### 6. Emergency Responders

When a dangerous condition is detected, the system can alert emergency responders.

The responder side can receive emergency information through the responder software.

## 📱 Two-Sided Software System

### Personal Software

The personal side is intended for people inside the affected area.

Main responsibilities:

- User location
- Emergency alerts
- Evacuation guidance
- Safe-route navigation

### Responder Software

The responder side is intended for emergency personnel.

Main responsibilities:

- Receive emergency alerts
- Monitor emergency information
- Locate affected users
- Support emergency response

## 🔄 Overall Workflow

```text
Sensors
   ↓
Arduino
   ↓
Raspberry Pi
   ↓
Data Processing / Machine Learning
   ↓
Emergency Classification
   ↓
Clear / Warning / Danger
   ↓
┌───────────────────────┬──────────────────────┐
│                       │                      │
User Software       Responder Software     Emergency Alert
│                       │                      │
Location            Responder Alert       Emergency Response
↓                       ↓
Mapping + Navigation
↓
Safe Evacuation Route
```

## 🗂️ Project Structure

```text
firefly/
│
├── app.py
├── floorplan.png
├── requirements.txt
│
├── screens/
│   └── ...
│
└── utils/
    ├── __init__.py
    ├── pathfinder.py
    ├── sensor_reader.py
    ├── simulator.py
    └── theme.py
```

### Important Files

**`app.py`** — Main application/interface.

**`utils/sensor_reader.py`** — Handles sensor-related functionality.

**`utils/simulator.py`** — Provides simulation functionality for emergency conditions and responders.

**`utils/pathfinder.py`** — Handles navigation/pathfinding using the mapped environment.

**`utils/theme.py`** — Contains UI/theme-related functionality.

**`floorplan.png`** — Used as the environment/floor-plan representation.

## 🛠️ Technologies

- Python
- OpenCV
- Arduino
- Raspberry Pi
- Machine Learning
- Computer Vision
- Pathfinding / Navigation
- Serial Communication
- Sensors

## 📦 Installation

Clone the repository:

```bash
git clone https://github.com/adityamaurya395/firefly.git
cd firefly
```

Install the required Python packages:

```bash
pip install -r requirements.txt
```

If OpenCV is not installed:

```bash
pip install opencv-python
```

## ▶️ Running the Project

From the project directory:

```bash
python app.py
```

If the application uses a Streamlit interface, run:

```bash
streamlit run app.py
```

## 🚨 Alert Logic

The intended alert flow is:

```text
Normal Condition
      ↓
Sensor Data
      ↓
Analysis
      ↓
┌─────────┬───────────┬─────────┐
│  Clear  │  Warning  │ Danger  │
└─────────┴───────────┴─────────┘
                         ↓
                  Emergency Response
```

## 🔬 Future Improvements

Potential improvements include:

- More accurate indoor positioning
- Improved fire/smoke detection using computer vision
- Better dynamic route calculation
- Real-time responder tracking
- Mobile application integration
- IoT/cloud communication
- Multi-floor building support
- More robust sensor-fusion and ML models
- Automatic hazard-zone mapping

## 📌 Project Status

**Development / Prototype**

Firefly is being developed as a smart emergency-response and evacuation prototype combining hardware, software, sensing, computer vision, machine learning, and navigation.
