# AI Mock Interview Coach & Resume Analyzer

An AI-powered web application designed to help candidates analyze their resumes, practice technical interviews, evaluate answers, and track interview performance.

## Features

- **Resume Analyzer:** Extracts resume information and analyzes technical skills, education, and projects.
- **AI Interview Questions:** Generates interview questions based on the selected role, topic, and difficulty using a locally running LLM.
- **Answer Evaluation:** Evaluates interview responses using NLP and semantic similarity.
- **Voice-Based Interviews:** Supports voice input and speech-to-text transcription using Faster-Whisper.
- **Performance Analytics:** Tracks interview scores, strengths, weaknesses, and progress.
- **PDF Reports:** Generates downloadable interview performance reports.
- **Interview History:** Stores and displays previous interview sessions.
- **ML Prediction:** Includes an experimental machine learning training and prediction pipeline.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Frontend | Streamlit |
| Backend | FastAPI |
| Database | SQLite, SQLAlchemy |
| AI / LLM | Ollama, Qwen 2.5 3B |
| NLP | Sentence Transformers |
| Speech Recognition | Faster-Whisper |
| Machine Learning | Scikit-learn |
| Data Analysis | Pandas, NumPy |
| Visualization | Matplotlib, Seaborn |
| PDF Generation | ReportLab |
| API | REST API |

## Project Structure

```text
mock-interview-coach/
│
├── backend/
│   └── app/
│       ├── api/
│       │   └── routes/
│       ├── core/
│       ├── database/
│       └── services/
│
├── frontend/
│   └── streamlit_app.py
│
├── models/
├── requirements.txt
├── test_ml_dataset.py
├── test_ml_training.py
├── test_project_extractor.py
├── test_resume_analyzer.py
├── test_resume_feedback.py
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/dhanuchaudharii/AI-Mock-Interview-Coach.git
cd AI-Mock-Interview-Coach
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up Ollama

Install Ollama and download the model:

```bash
ollama pull qwen2.5:3b
```

Ensure Ollama is running locally.

### 5. Download the Faster-Whisper model

The Faster-Whisper model files are excluded from this repository. Download the `base` model through the Faster-Whisper library and configure the application to use the local model directory.

### 6. Start the backend

```bash
python -m uvicorn backend.app.main:app --reload
```

Backend URL: http://127.0.0.1:8000

API documentation: http://127.0.0.1:8000/docs

### 7. Start the frontend

Open another terminal:

```bash
streamlit run frontend/streamlit_app.py
```

Frontend URL: http://localhost:8501

## Machine Learning Note

The project includes an experimental ML training and prediction pipeline. Model training requires sufficient interview records. Prediction results depend on the availability of trained model artifacts.

## Future Improvements

- Improve ML prediction using a larger interview dataset.
- Add more technical interview categories.
- Enhance resume analysis and feedback.
- Improve deployment and scalability.
- Add additional reporting and analytics features.

## Application Screenshots

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Resume Analyzer
![Resume Analyzer](screenshots/resume-analyzer.png)

### Start Interview
![Start Interview](screenshots/start-interview.png)

### Interview Results
![Interview Results](screenshots/interview-results.png)

### Performance Analytics
![Performance Analytics](screenshots/analytics.png)

## Author

**Dhananjay Chaudhari**

GitHub: https://github.com/dhanuchaudharii

LinkedIn: https://www.linkedin.com/in/dhanuchaudhari/ 

