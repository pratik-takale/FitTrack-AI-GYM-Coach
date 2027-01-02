#  AI Gym Coach

An AI-powered real-time gym coach that uses Computer Vision, Pose Detection, and AI Voice Feedback to help users perform exercises with proper form and track their workout progress.

---

##  Features

###  Authentication

* User Login & Registration
* Secure Session Management

###  Real-Time Exercise Tracking

* Real-Time Pose Detection
* Exercise Form Analysis
* Live Workout Monitoring

###  Supported Exercises

* Squats
* Push-ups
* Shoulder Press
* Biceps Curls
* Lunges

###  AI Coaching

* AI-Powered Form Feedback
* Real-Time Voice Guidance
* Personalized Workout Assistance using Groq LLM

###  Progress Tracking

* Workout History
* Repetition Counter
* Set Tracking
* Performance Monitoring

###  User Interface

* Responsive UI
* Interactive Dashboard
* Real-Time Metrics Display

---

#  Tech Stack

## Frontend

* Streamlit
* HTML
* CSS

## Backend

* Python

## AI / Machine Learning

* MediaPipe
* OpenCV
* Groq LLM

## Database

* SQLite

## Libraries Used

* streamlit-webrtc
* gTTS
* pandas

---

#  Project Structure

```bash
AI-Gym-Coach/
│
├── LandingPage/
│
├── Main App/
│   ├── services/
│   ├── pages/
│   ├── static/
│   ├── tutorial-info/
│   ├── main.py
│   ├── requirements.txt
│
├── .gitignore
└── README.md
```

---

#  Installation

## Clone Repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd ai-gym-coach
```

## Create Virtual Environment

```bash
python -m venv venv
```

### Windows

```bash
venv\Scripts\activate
```

### Linux / Mac

```bash
source venv/bin/activate
```

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

#  Environment Variables

Create a `.env` file inside the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

---

#  Run Application

Navigate to Main App:

```bash
cd "Main App"
```

Run Streamlit:

```bash
streamlit run main.py
```

Application will be available at:

```text
http://localhost:8501
```

---

# 📸 Screenshots

## Login Page

![Login Page](screenshots/login.png)

## Dashboard

![Dashboard](screenshots/home.png)

## Workout Detection

![Workout Detection](screenshots/pose detection.png)

## Workout History

![Workout History](screenshots/workout.png)

#  How It Works

1. User logs into the application.
2. Selects workout type and workout plan.
3. Camera captures body movements in real time.
4. MediaPipe detects body landmarks.
5. OpenCV processes exercise posture.
6. AI Coach analyzes form.
7. Voice feedback is generated using Groq + gTTS.
8. Workout statistics are stored in SQLite.
9. Users can review workout history and performance.

---

#  Future Enhancements

* Personalized Workout Recommendations
* Nutrition Tracking
* AI Chat Trainer
* Multi-Language Voice Support
* Mobile Application
* Cloud Deployment
* Advanced Analytics Dashboard

---

#  Project Highlights

✔ Real-Time Pose Detection

✔ AI Voice Coaching

✔ Computer Vision-Based Form Analysis

✔ Workout Tracking & Analytics

✔ Responsive Streamlit Dashboard

✔ SQLite Database Integration

✔ Groq LLM Integration

---

#  Author

**Pratik Takale**

Data Scientist | AI-ML

GitHub: https://github.com/pratik-takale

LinkedIn: Add Your LinkedIn Profile

Portfolio Project
## Day 7 — Workout Management & Persistence

### Features Implemented

- Authenticated workout session management.
- Configurable workout sets and repetition targets.
- Automatic set and workout completion.
- Real-time repetition persistence in PostgreSQL.
- Redis workout progress caching with TTL.
- WebSocket disconnection and reconnection recovery.
- Stream ownership validation and fencing.
- Persistent exercise form event tracking.
- Idempotent repetition and form event updates.
- Database transaction management and row-level locking.
- Graceful degradation during Redis failures.
- Paginated workout history.

### Engineering Patterns

- Repository Pattern
- Service Layer Pattern
- Database Transactions
- Row-Level Locking
- Idempotency
- Stream Fencing
- Fault Tolerance

### Testing

- Unit Testing
- REST API Integration Testing
- WebSocket Integration Testing
- Redis Failure and Recovery Testing
- Concurrent Database Update Testing
- Regression Testing


## AI Coaching Engine

FitTrack includes an asynchronous AI coaching engine
that provides real-time workout feedback based on
exercise performance and detected form issues.

### Features

- Groq LLM integration with structured responses.
- Event-driven coaching architecture.
- Rule-based fallback feedback.
- Asynchronous background workers.
- Redis-based cooldown and event deduplication.
- PostgreSQL coaching feedback persistence.
- Authenticated feedback history API.
- Real-time feedback delivery through WebSocket.
- Graceful degradation when the LLM is unavailable.
- Unit and integration testing.

### Coaching Events

- workout_started
- set_started
- set_completed
- workout_completed
- form_issue
- no_pose_detected

### Coaching Architecture

Pose Detection
    → Detection Engine
    → Coaching Event Tracker
    → Redis Admission Control
    → Asynchronous Coaching Pipeline
    → Groq LLM / Rule-Based Fallback
    → PostgreSQL Persistence
    → WebSocket Feedback Delivery

### Feedback History API

GET /api/v1/workouts/{session_id}/coach-feedback

Query parameters:

- page: Default 1
- page_size: Default 20

Authentication: Bearer access token required.

### WebSocket Feedback

Client message:

```json
{
    "type": "coach_poll"
}
```

The server returns available coaching feedback
for the authenticated workout connection.

### Limitations

- Pose analysis depends on camera placement and
  landmark visibility.
- Exercise form detection uses rule-based thresholds.
- Coaching jobs use an in-memory bounded queue.
- The system is not a replacement for a qualified
  fitness professional.
## React Frontend Architecture

The FitTrack frontend is built using React, TypeScript,
Vite and Tailwind CSS.

### Frontend Features

- Feature-based application architecture
- Responsive dashboard layout
- React Router navigation
- Reusable UI component library
- Centralized Axios API client
- TanStack Query server state management
- Zod environment validation
- In-memory access token management
- Centralized API error handling
- FastAPI CORS integration
- Vitest and React Testing Library unit tests

### Run Frontend

1. Navigate to the frontend directory.
2. Run npm install.
3. Copy .env.example to .env.local.
4. Run npm run dev.

Frontend: http://localhost:5173
Backend: http://localhost:8000

### Run Frontend Tests

npm run test
npm run lint
npm run build