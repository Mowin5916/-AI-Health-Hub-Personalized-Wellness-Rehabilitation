# AI Health Hub 🧠🌱

An intelligent, dual-purpose platform designed to provide empathetic support for patient rehabilitation and personalized coaching for building healthy habits. This project combines a FastAPI backend with a Streamlit frontend to deliver a seamless user experience.

## Vision

The AI Health Hub aims to bridge the gap between static health routines and the dynamic, real-time needs of individuals. By understanding not just *what* a user says but *how* they feel, the platform provides adaptive care and motivation, reducing patient frustration and empowering caregivers.

-----

## Key Features

### 🧠 Neuro-Holistic Care Agent

  * **Speech Emotion + Intent Fusion:** Analyzes vocal tone (emotion) and spoken words (intent) from audio clips to generate complete, empathetic messages for caregivers.
  * **Care Routine Auto-Tweaker:** Intelligently suggests modifications to the daily rehabilitation plan based on the patient's real-time mood and fatigue levels, preventing burnout.
  * **Multilingual & Pictographic UI:** Ensures accessibility with support for multiple languages and an icon-based communication board for patients with severe speech loss.
  * **Real-time State Monitoring:** Simulates the classification of a patient's state (e.g., Calm, Anxious, Fatigued) to provide context for care.

### 🌱 Health Habit Builder

  * **AI-Personalized Challenges:** Generates unique daily goals based on the user's own defined habits and preferences.
  * **Streak & Progress Tracking:** Motivates users by visualizing their consistency with a calendar heatmap and current/longest streak counters.
  * **AI Habit Coach:** An interactive chatbot that provides encouragement and advice to help users stay on track with their wellness goals.
  * **Custom Habit Management:** Allows users to define their own habits, which the AI then uses for personalization.

### 📊 Advanced Data Visualization

  * **Progress Dashboard:** A dedicated page to visualize user progress, including weekly completion rates and an overall breakdown of completed vs. pending challenges.

-----

## Tech Stack

  * **Backend:** FastAPI, Uvicorn
  * **Frontend:** Streamlit
  * **Database:** SQLAlchemy, SQLite
  * **AI / Machine Learning:** LangChain, Google Gemini API
  * **Core Libraries:** Pandas, Plotly, Pydantic, Passlib, Python-JOSE
  * **Environment:** Python 3.9+

-----

## Project Structure

```
ai_health_hub/
├── .venv/
├── backend/
│   ├── __init__.py
│   ├── .env
│   ├── ai_core.py
│   ├── auth.py
│   ├── content_library.py
│   ├── crud.py
│   ├── database.py
│   ├── dependencies.py
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   └── security.py
│
├── frontend/
│   ├── __init__.py
│   ├── app.py
│   ├── careplan_dashboard.py
│   ├── habit_dashboard.py
│   ├── neuro_dashboard.py
│   └── progress_dashboard.py
│
└── requirements.txt
```

-----

## 🚀 Setup and Installation

### Prerequisites

  * Python 3.9 or higher
  * A Google API Key with the Gemini API enabled.

### Step 1: Clone the Repository

```bash
git clone <your-repository-url>
cd ai_health_hub
```

### Step 2: Create and Activate Virtual Environment

  * **Windows:**
    ```bash
    python -m venv venv
    venv\Scripts\activate
    ```
  * **macOS / Linux:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Set Up Environment Variables

1.  Navigate into the `backend` directory.
2.  Create a new file named `.env`.
3.  Add your Google API key to the file like this:
    ```
    GOOGLE_API_KEY="YOUR_GOOGLE_API_KEY_HERE"
    ```

-----

## ▶️ How to Run

You will need two separate terminals, both navigated to the project's root directory (`ai_health_hub/`).

### 1\. Start the Backend Server

In your first terminal, run:

```bash
uvicorn backend.main:app --reload --port 8000
```

### 2\. Start the Frontend Application

In your second terminal, run:

```bash
streamlit run frontend/app.py
```

Open your web browser and navigate to `http://localhost:8501`.

-----

## 🗺️ Future Roadmap

  * **Phase 1 (Enhanced Integration):**
      * Integrate real-time audio streaming for live speech analysis.
      * Connect with wearable device APIs (e.g., Fitbit, Apple Health) for richer data.
  * **Phase 2 (Advanced AI):**
      * Train custom Speech Emotion Recognition (SER) models for higher accuracy.
      * Implement anomaly detection to proactively alert caregivers to health concerns.
  * **Phase 3 (Platform Expansion):**
      * Develop a native mobile application for a seamless user experience.
      * Launch interactive, AI-driven cognitive games for rehabilitation.
      * Add a dedicated module for caregiver support and burnout prevention.