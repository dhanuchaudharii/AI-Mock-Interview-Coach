import os
import streamlit as st
import requests
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="AI Mock Interview Coach",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================================
# BACKEND API CONFIGURATION
# ==========================================================

try:
    API_URL = st.secrets["API_URL"]
except Exception:
    API_URL = os.getenv(
        "API_URL",
        "http://127.0.0.1:8000"
    )

API_URL = API_URL.rstrip("/")

# ==========================================================
# CUSTOM CSS
# ==========================================================

st.markdown("""
<style>
/* ---------- Global application theme ---------- */
.stApp {
    background:
        radial-gradient(circle at 8% 0%, rgba(14, 165, 233, 0.13), transparent 28%),
        radial-gradient(circle at 95% 8%, rgba(99, 102, 241, 0.12), transparent 25%),
        #0B1120;
    color: #E2E8F0;
}
.block-container {
    max-width: 1480px;
    padding-top: 1.7rem;
    padding-bottom: 2.5rem;
}
h1, h2, h3, h4 { color: #F8FAFC !important; letter-spacing: -0.02em; }
p, label, [data-testid="stMarkdownContainer"] { color: #CBD5E1; }
small, .stCaption { color: #94A3B8 !important; }

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #111B2E 0%, #0F172A 100%);
    border-right: 1px solid #26364D;
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h1 {
    font-size: 1.45rem;
    font-weight: 750;
    letter-spacing: -0.04em;
}
[data-testid="stSidebar"] p { color: #CBD5E1; }
[data-testid="stSidebar"] [role="radiogroup"] label {
    padding: 0.42rem 0.55rem;
    border-radius: 9px;
}

/* ---------- Hero section ---------- */
.hero-panel {
    padding: 1.35rem 1.55rem;
    border: 1px solid rgba(56, 189, 248, 0.25);
    border-radius: 18px;
    background: linear-gradient(115deg, rgba(14, 165, 233, 0.16), rgba(99, 102, 241, 0.10) 55%, rgba(21, 31, 50, 0.92));
    box-shadow: 0 12px 35px rgba(0, 0, 0, 0.18);
    margin-bottom: 1rem;
}
.hero-kicker {
    color: #7DD3FC;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.13em;
    text-transform: uppercase;
    margin-bottom: 0.35rem;
}
.hero-title {
    color: #F8FAFC;
    font-size: 1.8rem;
    font-weight: 750;
    letter-spacing: -0.04em;
    margin: 0;
}
.hero-subtitle {
    color: #CBD5E1;
    font-size: 0.98rem;
    margin-top: 0.45rem;
    margin-bottom: 0;
}

/* ---------- Metric cards ---------- */
[data-testid="stMetric"] {
    background: linear-gradient(145deg, #17243A, #121D30);
    border: 1px solid #2B3D56;
    padding: 1rem 1.05rem;
    border-radius: 14px;
    min-height: 112px;
    box-shadow: 0 8px 22px rgba(0, 0, 0, 0.12);
}
[data-testid="stMetricLabel"] { color: #A8B8CC !important; font-size: 0.83rem; }
[data-testid="stMetricValue"] { color: #7DD3FC !important; font-weight: 750; }
[data-testid="stMetricDelta"] { font-size: 0.78rem; }

/* ---------- Interactive components ---------- */
div.stButton > button, div.stDownloadButton > button {
    background: linear-gradient(100deg, #0284C7, #2563EB);
    color: #FFFFFF;
    border: 1px solid rgba(125, 211, 252, 0.25);
    border-radius: 10px;
    min-height: 42px;
    font-weight: 650;
    transition: all 0.18s ease;
}
div.stButton > button:hover, div.stDownloadButton > button:hover {
    background: linear-gradient(100deg, #0369A1, #1D4ED8);
    color: #FFFFFF;
    border-color: #7DD3FC;
    transform: translateY(-1px);
}
div[data-testid="stTextInput"] input,
div[data-testid="stTextArea"] textarea,
div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
    background: #111D30;
    border-color: #334861;
    border-radius: 9px;
    color: #E2E8F0;
}
[data-testid="stFileUploader"] {
    background: rgba(17, 29, 48, 0.7);
    border: 1px dashed #3B5877;
    border-radius: 12px;
    padding: 0.5rem;
}
[data-testid="stExpander"] {
    background: rgba(17, 29, 48, 0.55);
    border: 1px solid #2B3D56;
    border-radius: 11px;
}
[data-testid="stDataFrame"] {
    border: 1px solid #2B3D56;
    border-radius: 11px;
}
.stProgress > div > div > div > div {
    background: linear-gradient(90deg, #0EA5E9, #6366F1);
}
hr { border-color: #26364D; }
.stAlert { border-radius: 10px; }
</style>
""", unsafe_allow_html=True)


# ==========================================================
# SESSION STATE
# ==========================================================

DEFAULT_STATE = {
    "interview_session_id": None,
    "interview_questions": [],
    "interview_generated": False,
    "interview_evaluations": {},
    "interview_report": None,
    "interview_completed": False,
    "selected_history_report": None,
    "interview_mode": "Text-Based",
    "voice_transcripts": {},
    "dashboard_navigation": "Dashboard"
}

for key, value in DEFAULT_STATE.items():
    if key not in st.session_state:
        st.session_state[key] = (
            value.copy() if isinstance(value, (dict, list))
            else value
        )


# ==========================================================
# HELPER FUNCTIONS
# ==========================================================

def navigate_to(page):
    """
    Navigate to another page using the sidebar radio callback.
    This callback runs before the next script execution.
    """
    st.session_state["dashboard_navigation"] = page


def get_api_status():
    try:
        response = requests.get(
            f"{API_URL}/api/v1/system",
            timeout=5
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException:
        return None


def get_interview_history():
    try:
        response = requests.get(
            f"{API_URL}/api/v1/interview/sessions",
            timeout=10
        )
        response.raise_for_status()
        result = response.json()
        return result.get("sessions", []), None
    except requests.RequestException as error:
        return [], str(error)


def transcribe_voice_audio(audio_file):
    response = None

    try:
        response = requests.post(
            f"{API_URL}/api/v1/voice/transcribe",
            files={
                "file": (
                    audio_file.name,
                    audio_file.getvalue(),
                    audio_file.type or "audio/wav"
                )
            },
            timeout=180
        )
        response.raise_for_status()
        return response.json(), None

    except requests.RequestException as error:
        try:
            detail = response.json().get("detail", str(error))
        except Exception:
            detail = str(error)

        return None, detail


def submit_interview_answer(session_id, question_id, answer):
    try:
        response = requests.post(
            f"{API_URL}/api/v1/interview/sessions/"
            f"{session_id}/questions/{question_id}/answer",
            json={"candidate_answer": answer.strip()},
            timeout=120
        )

        if response.status_code == 200:
            return response.json(), None

        try:
            detail = response.json().get("detail", response.text)
        except ValueError:
            detail = response.text

        return None, detail

    except requests.RequestException as error:
        return None, str(error)


# ==========================================================
# PDF REPORT DOWNLOAD
# ==========================================================

def display_pdf_download_button(session_id):

    pdf_state_key = f"pdf_report_{session_id}"

    if st.button(
        "Generate PDF Report",
        key=f"generate_pdf_{session_id}",
        type="primary"
    ):
        st.session_state.pop(pdf_state_key, None)

        try:
            with st.spinner("Generating PDF report..."):
                response = requests.get(
                    f"{API_URL}/api/v1/interview/sessions/"
                    f"{session_id}/report/pdf",
                    timeout=60
                )

            if response.status_code == 200:
                st.session_state[pdf_state_key] = response.content
                st.success("PDF report generated successfully!")

            else:
                try:
                    error_detail = response.json().get(
                        "detail", response.text
                    )
                except ValueError:
                    error_detail = response.text

                st.error(f"PDF generation failed: {error_detail}")

        except requests.Timeout:
            st.error("PDF generation timed out. Please try again.")

        except requests.RequestException as error:
            st.error(f"PDF download error: {error}")

    if pdf_state_key in st.session_state:
        st.download_button(
            label="⬇️ Download Interview Report (PDF)",
            data=st.session_state[pdf_state_key],
            file_name=f"interview_report_{session_id}.pdf",
            mime="application/pdf",
            key=f"download_pdf_{session_id}",
            type="primary"
        )


# ==========================================================
# RESUME RESULTS
# ==========================================================

def display_resume_results(result):

    analysis = result.get("analysis", {})
    score_data = analysis.get("resume_score", {})

    role_data = score_data.get("role_relevance", {})
    project_data = score_data.get("project_relevance", {})
    evidence_data = role_data.get("skill_evidence", {})
    feedback = analysis.get("feedback", {})

    st.success("Resume analyzed successfully!")

    st.header("Resume Overview")

    col1, col2, col3 = st.columns(3)

    col1.write(f"**Filename:** {result.get('filename', 'N/A')}")
    col2.write(f"**Target Role:** {result.get('target_role', 'N/A')}")
    col3.write(
        f"**Profile Type:** "
        f"{score_data.get('profile_type', 'N/A').title()}"
    )

    st.divider()
    st.header("Resume Score")

    col1, col2, col3 = st.columns(3)

    total_score = score_data.get("total_score", 0)
    role_score = role_data.get("relevance_percentage", 0)
    total_skills = analysis.get("total_skills", 0)

    col1.metric("Overall Resume Score", f"{total_score}/100")
    col2.metric("Role Relevance", f"{role_score}%")
    col3.metric("Total Skills", total_skills)

    st.progress(max(0.0, min(float(total_score) / 100, 1.0)))

    st.subheader("Score Breakdown")

    score_breakdown = score_data.get("score_breakdown", {})

    if score_breakdown:
        rows = [
            {
                "Category": category.replace("_", " ").title(),
                "Obtained Score": values.get("score", 0),
                "Maximum Score": values.get("maximum", 0)
            }
            for category, values in score_breakdown.items()
        ]

        st.dataframe(rows, use_container_width=True, hide_index=True)
    else:
        st.info("Score breakdown is not available.")

    st.divider()
    st.header("Skill Evidence Classification")

    summary = evidence_data.get("summary", {})

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Demonstrated", summary.get("demonstrated", 0))
    col2.metric("Listed Only", summary.get("listed_only", 0))
    col3.metric("Education Only", summary.get("education_only", 0))
    col4.metric("Not Found", summary.get("not_found", 0))

    evidence_skills = evidence_data.get("skills", [])

    if evidence_skills:
        evidence_rows = [
            {
                "Skill": item.get("skill", "N/A"),
                "Evidence Status": item.get(
                    "status", "N/A"
                ).replace("_", " ").title(),
                "Evidence Sources": ", ".join(
                    item.get("sources", [])
                )
            }
            for item in evidence_skills
        ]

        st.dataframe(
            evidence_rows,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No individual skill evidence available.")

    st.divider()
    st.header("Project Relevance Analysis")

    overall_project_score = project_data.get(
        "overall_relevance_percentage", 0
    )

    st.metric(
        "Overall Project Relevance",
        f"{overall_project_score}%"
    )

    st.progress(
        max(0.0, min(float(overall_project_score) / 100, 1.0))
    )

    st.markdown("**Overall Matched Skills**")

    overall_matched = project_data.get("matched_skills", [])

    if overall_matched:
        st.write(", ".join(overall_matched))
    else:
        st.info("No matched project skills.")

    st.markdown("**Overall Missing Recommended Skills**")

    overall_missing = project_data.get(
        "missing_recommended_skills", []
    )

    if overall_missing:
        st.write(", ".join(overall_missing))
    else:
        st.success("No missing project skills.")

    st.subheader("Individual Project Analysis")

    project_list = project_data.get("projects", [])

    if project_list:
        for index, project in enumerate(project_list, start=1):

            project_name = project.get(
                "project_name", f"Project {index}"
            )

            rank = project.get("rank", index)

            with st.expander(
                f"Rank {rank}: {project_name}",
                expanded=True
            ):
                col1, col2, col3 = st.columns(3)

                relevance = project.get("relevance_percentage", 0)

                col1.metric("Project Relevance", f"{relevance}%")
                col2.metric(
                    "Matched Skills",
                    project.get("matched_skill_count", 0)
                )
                col3.metric(
                    "Required Skills",
                    project.get("total_required_skills", 0)
                )

                st.progress(
                    max(0.0, min(float(relevance) / 100, 1.0))
                )

                st.markdown("**Matched Skills**")

                matched = project.get("matched_skills", [])

                if matched:
                    for skill in matched:
                        st.write(f"✅ {skill}")
                else:
                    st.info("No matched skills.")

                st.markdown("**Missing Recommended Skills**")

                missing = project.get(
                    "missing_recommended_skills", []
                )

                if missing:
                    for skill in missing:
                        st.write(f"⚠️ {skill}")
                else:
                    st.success("No missing skills.")
    else:
        st.info("No project relevance data available.")

    st.divider()
    st.header("Role-Based Skill Analysis")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Matched Skills")

        matched_skills = role_data.get("matched_skills", [])

        if matched_skills:
            for skill in matched_skills:
                st.write(f"✅ {skill}")
        else:
            st.info("No matched skills available.")

    with col2:
        st.subheader("Missing Recommended Skills")

        missing_skills = role_data.get(
            "missing_recommended_skills", []
        )

        if missing_skills:
            for skill in missing_skills:
                st.write(f"⚠️ {skill}")
        else:
            st.success("No missing skills.")

    st.divider()
    st.header("Resume Improvement Feedback")

    with st.expander("Strengths", expanded=True):
        for item in feedback.get("strengths", []):
            st.write(f"✅ {item}")

    with st.expander("Improvement Suggestions", expanded=True):
        for item in feedback.get("suggestions", []):
            st.write(f"💡 {item}")

    with st.expander("Missing Resume Sections"):
        for item in feedback.get("missing_sections", []):
            st.write(f"⚠️ {item}")

    st.divider()
    st.header("Extracted Resume Information")

    with st.expander("Technical Skills"):
        st.json(analysis.get("skills", {}))

    with st.expander("Education"):
        st.json(analysis.get("education", []))

    with st.expander("Experience"):
        st.json(analysis.get("experience", []))

    with st.expander("Projects"):
        st.json(analysis.get("projects", []))

    with st.expander("Complete API Response"):
        st.json(result)


# ==========================================================
# FINAL INTERVIEW REPORT
# ==========================================================

def display_interview_report(report_result):

    report = report_result.get("report", report_result)

    st.divider()
    st.header("🏆 Final Interview Performance Report")

    total_score = report.get("total_score", 0)
    total_questions = report.get("total_questions", 0)
    answered_questions = report.get("answered_questions", 0)

    col1, col2, col3 = st.columns(3)

    col1.metric("Overall Score", f"{total_score}/10")
    col2.metric("Total Questions", total_questions)
    col3.metric("Answered Questions", answered_questions)

    st.write(f"**Candidate:** {report.get('candidate_name', 'N/A')}")
    st.write(f"**Target Role:** {report.get('target_role', 'N/A')}")
    st.write(f"**Topic:** {report.get('topic', 'N/A')}")
    st.write(f"**Difficulty:** {report.get('difficulty', 'N/A')}")
    st.write(
        f"**Interview Status:** "
        f"{str(report.get('status', 'N/A')).title()}"
    )

    st.divider()
    st.subheader("Question-wise Performance")

    questions = report.get("questions", [])

    if questions:
        for question in questions:

            question_number = question.get("question_number", "?")
            score = question.get("score", 0)

            with st.expander(
                f"Question {question_number} | Score: {score}/10"
            ):
                st.write("**Question:**")
                st.write(question.get("question_text", "N/A"))

                st.write("**Your Answer:**")
                st.write(question.get("candidate_answer", "N/A"))

                st.metric("Score", f"{score}/10")

                evaluation = question.get("evaluation") or {}

                st.info(
                    evaluation.get(
                        "feedback", "No feedback available."
                    )
                )

                if evaluation:
                    st.write(
                        "**Semantic Similarity:** "
                        f"{evaluation.get('semantic_similarity', 0)}%"
                    )

                    st.write(
                        "**Keyword Coverage:** "
                        f"{evaluation.get('keyword_coverage', 0)}%"
                    )

                    st.write("**Strengths:**")

                    for item in evaluation.get("strengths", []):
                        st.write(f"✅ {item}")

                    st.write("**Suggestions:**")

                    for item in evaluation.get("suggestions", []):
                        st.write(f"💡 {item}")
    else:
        st.info("Question-wise report data is not available.")

    with st.expander("Complete Report API Response"):
        st.json(report_result)


# ==========================================================
# SIDEBAR NAVIGATION
# ==========================================================

st.sidebar.markdown("# 🎯 Interview Coach")
st.sidebar.caption("AI-Powered Career Preparation")
st.sidebar.divider()

page_options = [
    "Dashboard",
    "Start Interview",
    "Resume Analyzer",
    "Performance Report",
    "Interview History",
    "Interview Analytics",
    "ML Performance Prediction"
]

page_icons = {
    "Dashboard": "🏠",
    "Start Interview": "🎯",
    "Resume Analyzer": "📄",
    "Performance Report": "📊",
    "Interview History": "🕒",
    "Interview Analytics": "📈",
    "ML Performance Prediction": "🤖"
}

page = st.sidebar.radio(
    "MAIN MENU",
    page_options,
    format_func=lambda x: f"{page_icons[x]}  {x}",
    key="dashboard_navigation"
)

st.sidebar.divider()

api_status = get_api_status()

if api_status is not None:
    st.sidebar.success("Backend Connected")
else:
    st.sidebar.error("Backend Disconnected")

st.sidebar.caption("AI/ML Engineer Preparation")
st.sidebar.caption("Version 2.1.0 | UI refresh")


# ==========================================================
# DASHBOARD
# ==========================================================

if page == "Dashboard":

    sessions, history_error = get_interview_history()

    st.markdown(
        """
        <div class="hero-panel">
            <div class="hero-kicker">AI-powered career preparation</div>
            <div class="hero-title">Welcome to AI Interview Coach</div>
            <p class="hero-subtitle">
                Analyze your resume, practice technical interviews, and track
                your progress from one workspace.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    if history_error:
        st.warning("Unable to retrieve interview statistics.")

    # ------------------------------------------
    # LIVE STATISTICS
    # ------------------------------------------

    total_interviews = len(sessions)

    completed_sessions = [
        s for s in sessions
        if str(s.get("status", "")).lower() == "completed"
    ]

    ongoing_sessions = [
        s for s in sessions
        if str(s.get("status", "")).lower()
        in ["in_progress", "pending"]
    ]

    scores = []

    for session in completed_sessions:
        try:
            scores.append(float(session.get("total_score", 0)))
        except (ValueError, TypeError):
            pass

    average_score = (
        sum(scores) / len(scores) if scores else 0
    )

    st.subheader("Platform Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Interviews", total_interviews)
    col2.metric("Completed Interviews", len(completed_sessions))
    col3.metric("Average Score", f"{average_score:.1f}/10")
    col4.metric("In Progress", len(ongoing_sessions))

    st.divider()

    # ------------------------------------------
    # QUICK ACTIONS
    # ------------------------------------------

    st.subheader("Quick Actions")

    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            st.markdown("### 🎯 Start Mock Interview")
            st.write(
                "Practice technical interviews with "
                "AI-generated questions."
            )

            st.button(
                "Start Interview →",
                key="dashboard_start_interview",
                use_container_width=True,
                on_click=navigate_to,
                args=("Start Interview",)
            )

    with col2:
        with st.container(border=True):
            st.markdown("### 📄 Analyze Resume")
            st.write(
                "Evaluate your resume and discover "
                "areas for improvement."
            )

            st.button(
                "Analyze Resume →",
                key="dashboard_resume",
                use_container_width=True,
                on_click=navigate_to,
                args=("Resume Analyzer",)
            )

    st.divider()

    # ------------------------------------------
    # ANALYTICS
    # ------------------------------------------

    st.subheader("Interview Analytics")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Interview Status Distribution")

        status_counts = {}

        for session in sessions:
            status = str(
                session.get("status", "Unknown")
            ).title()

            status_counts[status] = (
                status_counts.get(status, 0) + 1
            )

        if status_counts:
            st.bar_chart(status_counts, color="#38BDF8")
        else:
            st.info("No interview data available yet.")

    with col2:
        st.markdown("#### Interview Topic Distribution")

        topic_counts = {}

        for session in sessions:
            topic = session.get("topic", "Unknown")

            topic_counts[topic] = (
                topic_counts.get(topic, 0) + 1
            )

        if topic_counts:
            st.bar_chart(topic_counts, color="#818CF8")
        else:
            st.info("No topic data available yet.")

    st.divider()

    # ------------------------------------------
    # RECENT INTERVIEW ACTIVITY
    # ------------------------------------------

    st.subheader("Recent Interview Activity")

    if sessions:

        recent_rows = []

        for session in sessions[:5]:
            recent_rows.append({
                "Candidate": session.get("candidate_name", "N/A"),
                "Target Role": session.get("target_role", "N/A"),
                "Topic": session.get("topic", "N/A"),
                "Status": str(
                    session.get("status", "N/A")
                ).title(),
                "Score": session.get("total_score", 0)
            })

        st.dataframe(
            recent_rows,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info(
            "No recent interviews. Start your first mock "
            "interview to see activity here."
        )

    st.divider()

    # ------------------------------------------
    # PREPARATION TOPICS
    # ------------------------------------------

    st.subheader("Explore Interview Preparation Topics")

    topics = [
        ("🐍", "Python Programming"),
        ("🤖", "Machine Learning"),
        ("🧠", "Deep Learning"),
        ("📊", "Statistics and Probability"),
        ("🗄️", "SQL and Database"),
        ("💬", "Natural Language Processing"),
        ("👁️", "Computer Vision"),
        ("✨", "Generative AI and LLM")
    ]

    topic_columns = st.columns(4)

    for index, (emoji, topic) in enumerate(topics):
        with topic_columns[index % 4]:
            with st.container(border=True):
                st.markdown(f"### {emoji}")
                st.markdown(f"**{topic}**")
                st.caption("Interview preparation")

    st.divider()

    st.caption(
        "Powered by FastAPI | Ollama Qwen 2.5 3B | "
        "Sentence Transformers"
    )


# ==========================================================
# START INTERVIEW
# ==========================================================

elif page == "Start Interview":

    st.title("🎯 Start AI Mock Interview")

    st.caption(
        "Generate technical interview questions using "
        "Ollama - Qwen 2.5 3B."
    )

    st.divider()

    name = st.text_input("Candidate Name")

    target_role = st.selectbox(
        "Target Job Role",
        [
            "AI/ML Engineer",
            "Python Developer",
            "Data Scientist",
            "Full Stack Developer",
            "Java Developer"
        ]
    )

    topic = st.selectbox(
        "Select Interview Topic",
        [
            "Python Programming",
            "Machine Learning",
            "Deep Learning",
            "SQL",
            "NLP",
            "Generative AI"
        ]
    )

    difficulty = st.selectbox(
        "Difficulty Level",
        ["Beginner", "Intermediate", "Advanced"]
    )

    mode = st.selectbox(
        "Interview Mode",
        ["Text-Based", "Voice-Based"]
    )

    st.divider()

    if st.button("Create Interview Session", type="primary"):

        if not name.strip():
            st.warning("Please enter candidate name.")

        else:
            payload = {
                "candidate_name": name.strip(),
                "target_role": target_role,
                "topic": topic,
                "difficulty": difficulty,
                "mode": mode
            }

            try:
                with st.spinner("Creating interview session..."):
                    response = requests.post(
                        f"{API_URL}/api/v1/interview/sessions",
                        json=payload,
                        timeout=30
                    )

                if response.status_code == 200:

                    result = response.json()
                    session_id = result["session"]["id"]

                    st.session_state.interview_session_id = session_id
                    st.session_state.interview_questions = []
                    st.session_state.interview_generated = False
                    st.session_state.interview_evaluations = {}
                    st.session_state.interview_report = None
                    st.session_state.interview_completed = False
                    st.session_state.interview_mode = mode
                    st.session_state.voice_transcripts = {}

                    st.success("Interview session created successfully!")
                    st.write(f"**Session ID:** {session_id}")

                    st.info(
                        "Your interview session is ready. "
                        "Now generate AI questions."
                    )

                else:
                    st.error(
                        f"Session creation failed: {response.text}"
                    )

            except requests.RequestException as error:
                st.error(f"Backend connection error: {error}")

    session_id = st.session_state.interview_session_id

    if session_id:

        st.divider()
        st.subheader("AI Question Generation")

        st.write(f"Active Session ID: **{session_id}**")
        st.write(f"**Interview Mode:** {st.session_state.interview_mode}")

        if not st.session_state.interview_generated:

            if st.button("Generate AI Questions", type="primary"):

                try:
                    with st.spinner(
                        "Qwen AI is generating interview questions..."
                    ):
                        response = requests.post(
                            f"{API_URL}/api/v1/interview/sessions/"
                            f"{session_id}/generate-questions",
                            timeout=240
                        )

                    if response.status_code == 200:
                        result = response.json()

                        st.session_state.interview_questions = (
                            result.get("questions", [])
                        )

                        st.session_state.interview_generated = True

                        st.success(
                            "AI interview questions generated successfully!"
                        )

                        st.rerun()

                    else:
                        st.error(
                            f"Question generation failed: {response.text}"
                        )

                except requests.Timeout:
                    st.error(
                        "AI generation timed out. Please try again."
                    )

                except requests.RequestException as error:
                    st.error(f"Backend connection error: {error}")

        else:

            st.success("AI questions are ready!")

            questions = st.session_state.interview_questions
            total_questions = len(questions)

            st.write(f"Total Questions: **{total_questions}**")

            for question in questions:

                question_id = question["id"]
                question_number = question["question_number"]

                st.divider()
                st.subheader(f"Question {question_number}")
                st.write(question["question_text"])

                # ----------------------------------
                # ALREADY EVALUATED
                # ----------------------------------

                if question_id in st.session_state.interview_evaluations:

                    evaluation_data = (
                        st.session_state.interview_evaluations[question_id]
                    )

                    evaluation = (
                        evaluation_data.get("question", {})
                        .get("evaluation", {})
                    )

                    st.metric(
                        "Your Score",
                        f"{evaluation.get('score', 0)}/10"
                    )

                    st.info(
                        evaluation.get(
                            "feedback", "Evaluation completed."
                        )
                    )

                    with st.expander("View Evaluation Details"):

                        st.write(
                            "**Semantic Similarity:** "
                            f"{evaluation.get('semantic_similarity', 0)}%"
                        )

                        st.write(
                            "**Keyword Coverage:** "
                            f"{evaluation.get('keyword_coverage', 0)}%"
                        )

                        st.write("**Matched Keywords**")

                        matched = evaluation.get("matched_keywords", [])

                        if matched:
                            st.write(", ".join(matched))
                        else:
                            st.write("No matched keywords.")

                        st.write("**Missing Concepts**")

                        missing = evaluation.get("missing_concepts", [])

                        if missing:
                            st.write(", ".join(missing))
                        else:
                            st.success("No missing concepts.")

                        st.write("**Strengths**")

                        for item in evaluation.get("strengths", []):
                            st.write(f"✅ {item}")

                        st.write("**Suggestions**")

                        for item in evaluation.get("suggestions", []):
                            st.write(f"💡 {item}")

                # ----------------------------------
                # NOT YET EVALUATED
                # ----------------------------------

                else:

                    if st.session_state.interview_mode == "Voice-Based":

                        st.markdown("### 🎤 Record Your Answer")

                        audio_file = st.audio_input(
                            "Record your answer using microphone",
                            key=f"audio_{session_id}_{question_id}"
                        )

                        if audio_file:

                            if st.button(
                                "Transcribe Audio",
                                key=f"transcribe_{session_id}_{question_id}"
                            ):

                                with st.spinner(
                                    "Converting speech into text..."
                                ):
                                    result, error = transcribe_voice_audio(
                                        audio_file
                                    )

                                if error:
                                    st.error(
                                        f"Transcription failed: {error}"
                                    )

                                else:
                                    transcription = result.get(
                                        "transcription", ""
                                    )

                                    transcript_key = (
                                        f"voice_answer_{session_id}_{question_id}"
                                    )

                                    st.session_state.voice_transcripts[
                                        question_id
                                    ] = transcription

                                    st.session_state[transcript_key] = (
                                        transcription
                                    )

                                    st.success(
                                        "Speech transcribed successfully!"
                                    )

                                    st.rerun()

                        transcript_key = (
                            f"voice_answer_{session_id}_{question_id}"
                        )

                        if question_id in st.session_state.voice_transcripts:

                            st.markdown("### 📝 Review Your Transcription")

                            candidate_answer = st.text_area(
                                "Edit your answer if required",
                                key=transcript_key,
                                height=150
                            )

                            if st.button(
                                "Submit Voice Answer",
                                key=f"submit_voice_{session_id}_{question_id}",
                                type="primary"
                            ):

                                if not candidate_answer.strip():
                                    st.warning("Please provide an answer.")

                                else:
                                    with st.spinner(
                                        "AI is evaluating your answer..."
                                    ):
                                        result, error = submit_interview_answer(
                                            session_id,
                                            question_id,
                                            candidate_answer
                                        )

                                    if error:
                                        st.error(
                                            f"Evaluation failed: {error}"
                                        )

                                    else:
                                        st.session_state.interview_evaluations[
                                            question_id
                                        ] = result

                                        st.success(
                                            "Voice answer evaluated successfully!"
                                        )

                                        st.rerun()

                    else:

                        with st.form(
                            key=f"answer_form_{session_id}_{question_id}"
                        ):

                            candidate_answer = st.text_area(
                                "Enter Your Answer",
                                height=150,
                                placeholder="Write your answer here..."
                            )

                            submitted = st.form_submit_button(
                                "Submit Answer",
                                type="primary"
                            )

                        if submitted:

                            if not candidate_answer.strip():
                                st.warning("Please enter your answer.")

                            else:
                                with st.spinner(
                                    "AI is evaluating your answer..."
                                ):
                                    result, error = submit_interview_answer(
                                        session_id,
                                        question_id,
                                        candidate_answer
                                    )

                                if error:
                                    st.error(
                                        f"Evaluation failed: {error}"
                                    )

                                else:
                                    st.session_state.interview_evaluations[
                                        question_id
                                    ] = result

                                    st.success(
                                        "Answer evaluated successfully!"
                                    )

                                    st.rerun()

            # ----------------------------------
            # INTERVIEW PROGRESS
            # ----------------------------------

            evaluated_count = len(
                st.session_state.interview_evaluations
            )

            st.divider()
            st.subheader("Interview Progress")

            progress = (
                evaluated_count / total_questions
                if total_questions else 0
            )

            st.progress(min(progress, 1.0))

            st.write(
                f"Evaluated: **{evaluated_count}/{total_questions}**"
            )

            # ----------------------------------
            # COMPLETE INTERVIEW
            # ----------------------------------

            if evaluated_count == total_questions and total_questions > 0:

                st.success(
                    "All interview answers have been evaluated!"
                )

                st.divider()
                st.subheader("Complete Your Interview")

                if not st.session_state.interview_completed:

                    if st.button("Complete Interview", type="primary"):

                        try:
                            with st.spinner(
                                "Completing interview and generating report..."
                            ):

                                complete_response = requests.post(
                                    f"{API_URL}/api/v1/interview/sessions/"
                                    f"{session_id}/complete",
                                    timeout=30
                                )

                                if complete_response.status_code == 200:

                                    st.session_state.interview_completed = True

                                    report_response = requests.get(
                                        f"{API_URL}/api/v1/interview/sessions/"
                                        f"{session_id}/report",
                                        timeout=30
                                    )

                                    if report_response.status_code == 200:

                                        st.session_state.interview_report = (
                                            report_response.json()
                                        )

                                        st.success(
                                            "Interview completed and report generated!"
                                        )

                                        st.rerun()

                                    else:
                                        st.error(
                                            "Interview completed, but report "
                                            "retrieval failed."
                                        )
                                        st.code(report_response.text)

                                else:
                                    st.error(
                                        "Interview completion failed."
                                    )
                                    st.code(complete_response.text)

                        except requests.Timeout:
                            st.error(
                                "Request timed out. Please check the backend."
                            )

                        except requests.RequestException as error:
                            st.error(
                                f"Backend connection error: {error}"
                            )

                else:
                    st.success("Your interview is completed.")

                    if st.session_state.interview_report is None:

                        if st.button("Fetch Final Report"):

                            try:
                                report_response = requests.get(
                                    f"{API_URL}/api/v1/interview/sessions/"
                                    f"{session_id}/report",
                                    timeout=30
                                )

                                if report_response.status_code == 200:
                                    st.session_state.interview_report = (
                                        report_response.json()
                                    )
                                    st.rerun()
                                else:
                                    st.error(report_response.text)

                            except requests.RequestException as error:
                                st.error(str(error))

                if st.session_state.interview_report:
                    display_interview_report(
                        st.session_state.interview_report
                    )

                    st.divider()
                    display_pdf_download_button(session_id)


# ==========================================================
# RESUME ANALYZER
# ==========================================================

elif page == "Resume Analyzer":

    st.title("📄 AI Resume Analyzer")

    st.caption(
        "Upload your resume to get role-based analysis "
        "and improvement suggestions."
    )

    st.divider()

    target_role = st.selectbox(
        "Select Target Job Role",
        [
            "Python Developer",
            "Data Scientist",
            "AI/ML Engineer",
            "Full Stack Developer",
            "Java Developer"
        ],
        index=2
    )

    uploaded_file = st.file_uploader(
        "Upload your PDF Resume",
        type=["pdf"]
    )

    if uploaded_file:

        st.success(f"Selected file: {uploaded_file.name}")

        if st.button("Analyze Resume", type="primary"):

            with st.spinner("Analyzing your resume..."):

                try:
                    files = {
                        "file": (
                            uploaded_file.name,
                            uploaded_file.getvalue(),
                            "application/pdf"
                        )
                    }

                    form_data = {"target_role": target_role}

                    response = requests.post(
                        f"{API_URL}/api/v1/resume/upload",
                        files=files,
                        data=form_data,
                        timeout=120
                    )

                    if response.status_code == 200:
                        display_resume_results(response.json())

                    else:
                        try:
                            error_detail = response.json().get(
                                "detail", response.text
                            )
                        except ValueError:
                            error_detail = response.text

                        st.error(
                            f"Resume analysis failed: {error_detail}"
                        )

                except requests.exceptions.Timeout:
                    st.error(
                        "The backend request timed out. Please try again."
                    )

                except requests.exceptions.ConnectionError:
                    st.error(
                        "Cannot connect to FastAPI backend. "
                        "Please start the backend server."
                    )

                except requests.RequestException as error:
                    st.error(f"API Error: {error}")

                except Exception as error:
                    st.error(f"Unexpected error: {error}")



# ==========================================================
# INTERVIEW ANALYTICS
# ==========================================================

elif page == "Interview Analytics":

    st.title("📈 Interview Analytics")
    st.caption(
        "Analyze completed interview sessions, score distribution, "
        "role performance, and question-wise performance."
    )
    st.divider()

    try:
        with st.spinner("Loading interview analytics..."):
            analytics_response = requests.get(
                f"{API_URL}/api/v1/analytics/",
                timeout=30
            )

        if analytics_response.status_code == 200:
            analytics_result = analytics_response.json()

            if analytics_result.get("status") != "success":
                st.warning(
                    analytics_result.get(
                        "message",
                        "Analytics data is not available."
                    )
                )
            else:
                overall = analytics_result.get("overall", {})
                role_performance = analytics_result.get(
                    "role_performance", []
                )
                question_performance = analytics_result.get(
                    "question_performance", []
                )
                score_distribution = overall.get(
                    "score_distribution", {}
                )

                # ------------------------------------------
                # OVERALL PERFORMANCE METRICS
                # ------------------------------------------

                st.subheader("Overall Interview Performance")

                metric1, metric2, metric3, metric4 = st.columns(4)

                metric1.metric(
                    "Completed Interviews",
                    overall.get("total_interviews", 0)
                )
                metric2.metric(
                    "Total Candidates",
                    overall.get("total_candidates", 0)
                )
                metric3.metric(
                    "Average Score",
                    f"{overall.get('average_score', 0)}/10"
                )
                metric4.metric(
                    "Highest Score",
                    f"{overall.get('highest_score', 0)}/10"
                )

                st.divider()

                # ------------------------------------------
                # SCORE DISTRIBUTION
                # ------------------------------------------

                st.subheader("Candidate Score Distribution")

                if score_distribution:
                    distribution_df = pd.DataFrame(
                        [
                            {
                                "Performance Level": level,
                                "Number of Interviews": count
                            }
                            for level, count in score_distribution.items()
                        ]
                    )

                    chart_col, details_col = st.columns(
                        [2, 1],
                        vertical_alignment="center"
                    )

                    with chart_col:
                        fig, ax = plt.subplots(figsize=(9, 4))
                        sns.barplot(
                            data=distribution_df,
                            x="Performance Level",
                            y="Number of Interviews",
                            ax=ax
                        )
                        ax.set_title("Interview Score Distribution")
                        ax.set_xlabel("Performance Level")
                        ax.set_ylabel("Number of Interviews")
                        ax.tick_params(axis="x", rotation=10)
                        fig.tight_layout()
                        st.pyplot(fig)
                        plt.close(fig)

                    with details_col:
                        st.dataframe(
                            distribution_df,
                            use_container_width=True,
                            hide_index=True
                        )
                else:
                    st.info("Score distribution data is not available.")

                st.divider()

                # ------------------------------------------
                # ROLE-WISE PERFORMANCE
                # ------------------------------------------

                st.subheader("Role-wise Performance")

                if role_performance:
                    role_df = pd.DataFrame(role_performance)

                    display_role_df = role_df.rename(
                        columns={
                            "target_role": "Target Role",
                            "count": "Interview Count",
                            "mean": "Average Score",
                            "max": "Highest Score",
                            "min": "Lowest Score"
                        }
                    )

                    st.dataframe(
                        display_role_df,
                        use_container_width=True,
                        hide_index=True
                    )

                    if {
                        "target_role", "mean"
                    }.issubset(role_df.columns):
                        fig, ax = plt.subplots(figsize=(9, 4))
                        sns.barplot(
                            data=role_df,
                            x="target_role",
                            y="mean",
                            ax=ax
                        )
                        ax.set_title("Average Score by Target Role")
                        ax.set_xlabel("Target Role")
                        ax.set_ylabel("Average Score (out of 10)")
                        ax.set_ylim(0, 10)
                        ax.tick_params(axis="x", rotation=15)
                        fig.tight_layout()
                        st.pyplot(fig)
                        plt.close(fig)
                else:
                    st.info("No role-wise performance data available.")

                st.divider()

                # ------------------------------------------
                # QUESTION-WISE PERFORMANCE
                # ------------------------------------------

                st.subheader("Question-wise Performance")

                if question_performance:
                    question_df = pd.DataFrame(question_performance)

                    display_question_df = question_df.rename(
                        columns={
                            "question_number": "Question Number",
                            "average_score": "Average Score",
                            "total_answers": "Total Answers"
                        }
                    )

                    st.dataframe(
                        display_question_df,
                        use_container_width=True,
                        hide_index=True
                    )

                    if {
                        "question_number", "average_score"
                    }.issubset(question_df.columns):
                        fig, ax = plt.subplots(figsize=(9, 4))
                        sns.barplot(
                            data=question_df,
                            x="question_number",
                            y="average_score",
                            ax=ax
                        )
                        ax.set_title("Average Score for Each Question")
                        ax.set_xlabel("Question Number")
                        ax.set_ylabel("Average Score (out of 10)")
                        ax.set_ylim(0, 10)
                        fig.tight_layout()
                        st.pyplot(fig)
                        plt.close(fig)
                else:
                    st.info("No question-wise performance data available.")

                st.divider()
                st.caption(
                    "Analytics are generated from completed interview "
                    "sessions stored in the application database."
                )

        else:
            try:
                error_detail = analytics_response.json().get(
                    "detail",
                    analytics_response.text
                )
            except ValueError:
                error_detail = analytics_response.text

            st.error(
                f"Unable to load analytics: {error_detail}"
            )

    except requests.Timeout:
        st.error(
            "Analytics request timed out. Please try again."
        )

    except requests.RequestException as error:
        st.error(
            f"Cannot connect to the analytics API: {error}"
        )


# ==========================================================
# ML PERFORMANCE PREDICTION
# ==========================================================

elif page == "ML Performance Prediction":

    st.title("🤖 ML-Based Candidate Performance Prediction")

    st.caption(
        "Train Machine Learning models and predict candidate "
        "interview performance using historical interview data."
    )

    st.divider()

    # ------------------------------------------
    # MODEL TRAINING
    # ------------------------------------------

    st.subheader("1. ML Model Training")

    st.write(
        "Train and compare Linear Regression, Random Forest "
        "and Gradient Boosting models."
    )

    if st.button("Train ML Models", type="primary"):

        try:
            with st.spinner("Preparing dataset and training models..."):

                response = requests.post(
                    f"{API_URL}/api/v1/ml/train",
                    timeout=120
                )

            result = response.json()

            if response.status_code == 200:

                if result.get("status") == "insufficient_data":

                    st.warning("Insufficient Training Data")

                    col1, col2 = st.columns(2)

                    col1.metric(
                        "Available Records",
                        result.get("available_records", 0)
                    )

                    col2.metric(
                        "Minimum Required",
                        result.get("minimum_records", 20)
                    )

                    st.info(
                        "Complete more mock interviews to build "
                        "a larger training dataset."
                    )

                else:

                    st.success("ML model trained successfully!")

                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Best Model",
                        result.get("best_model", "N/A")
                    )

                    col2.metric(
                        "Training Records",
                        result.get("training_records", 0)
                    )

                    col3.metric(
                        "Testing Records",
                        result.get("testing_records", 0)
                    )

                    st.metric(
                        "Best Model MAE",
                        result.get("best_mae", 0)
                    )

                    st.subheader("Model Comparison")

                    model_results = result.get(
                        "model_results", []
                    )

                    if model_results:

                        st.dataframe(
                            pd.DataFrame(model_results),
                            use_container_width=True,
                            hide_index=True
                        )

                    st.success(
                        "Best model saved successfully using Joblib."
                    )

            else:

                st.error(
                    result.get("detail", "Model training failed.")
                )

        except requests.Timeout:

            st.error("Training request timed out.")

        except requests.RequestException as error:

            st.error(f"Backend connection error: {error}")

    st.divider()

    # ------------------------------------------
    # CANDIDATE PERFORMANCE PREDICTION
    # ------------------------------------------

    st.subheader("2. Predict Candidate Performance")

    st.write(
        "Enter interview configuration details to estimate "
        "expected candidate performance."
    )

    with st.form("ml_prediction_form"):

        col1, col2 = st.columns(2)

        with col1:

            prediction_role = st.selectbox(
                "Target Job Role",
                [
                    "AI/ML Engineer",
                    "Python Developer",
                    "Data Scientist",
                    "Full Stack Developer",
                    "Java Developer"
                ],
                key="ml_prediction_role"
            )

            prediction_topic = st.selectbox(
                "Interview Topic",
                [
                    "Python Programming",
                    "Machine Learning",
                    "Deep Learning",
                    "SQL",
                    "NLP",
                    "Generative AI"
                ],
                key="ml_prediction_topic"
            )

        with col2:

            prediction_difficulty = st.selectbox(
                "Difficulty",
                [
                    "Beginner",
                    "Intermediate",
                    "Advanced"
                ],
                key="ml_prediction_difficulty"
            )

            prediction_mode = st.selectbox(
                "Interview Mode",
                [
                    "Text-Based",
                    "Voice-Based"
                ],
                key="ml_prediction_mode"
            )

        predict_button = st.form_submit_button(
            "Predict Performance",
            type="primary",
            use_container_width=True
        )

    if predict_button:

        payload = {
            "target_role": prediction_role,
            "topic": prediction_topic,
            "difficulty": prediction_difficulty,
            "mode": prediction_mode
        }

        try:

            with st.spinner("Predicting candidate performance..."):

                response = requests.post(
                    f"{API_URL}/api/v1/ml/predict",
                    json=payload,
                    timeout=30
                )

            if response.status_code == 200:

                prediction = response.json()

                st.success("Performance prediction generated!")

                col1, col2 = st.columns(2)

                col1.metric(
                    "Predicted Interview Score",
                    f"{prediction.get('predicted_score', 0)}/10"
                )

                col2.metric(
                    "Performance Category",
                    prediction.get(
                        "performance_category", "N/A"
                    )
                )

                st.info(
                    "This is a model-based estimate, not a guaranteed "
                    "actual interview score."
                )

            else:

                try:
                    error_detail = response.json().get(
                        "detail", response.text
                    )
                except ValueError:
                    error_detail = response.text

                st.warning(error_detail)

                if response.status_code == 503:

                    st.info(
                        "Train and save a valid ML model before "
                        "requesting predictions."
                    )

        except requests.Timeout:

            st.error("Prediction request timed out.")

        except requests.RequestException as error:

            st.error(f"Backend connection error: {error}")

    st.divider()

    st.subheader("3. ML Development Information")

    st.write("**Algorithms used:**")

    st.write("- Linear Regression")
    st.write("- Random Forest Regressor")
    st.write("- Gradient Boosting Regressor")

    st.write("**Evaluation metrics:**")

    st.write("- MAE: Mean Absolute Error")
    st.write("- MSE: Mean Squared Error")
    st.write("- RMSE: Root Mean Squared Error")
    st.write("- R²: Coefficient of Determination")

    st.caption(
        "Model predictions depend on the quantity and quality "
        "of historical interview data."
    )


# ==========================================================
# PERFORMANCE REPORT
# ==========================================================

elif page == "Performance Report":

    st.title("📊 Performance Report")

    session_id = st.session_state.interview_session_id

    if session_id and st.session_state.interview_completed:

        if st.session_state.interview_report:

            display_interview_report(
                st.session_state.interview_report
            )

            st.divider()
            display_pdf_download_button(session_id)

        else:

            st.info("Final report is not loaded yet.")

            if st.button("Load Performance Report"):

                try:
                    response = requests.get(
                        f"{API_URL}/api/v1/interview/sessions/"
                        f"{session_id}/report",
                        timeout=30
                    )

                    if response.status_code == 200:
                        st.session_state.interview_report = response.json()
                        st.rerun()
                    else:
                        st.error(response.text)

                except requests.RequestException as error:
                    st.error(str(error))

    else:
        st.info(
            "Complete an interview first to view its performance report."
        )


# ==========================================================
# INTERVIEW HISTORY
# ==========================================================

elif page == "Interview History":

    st.title("🕒 Interview History")

    sessions, error = get_interview_history()

    if error:
        st.error(f"Backend connection error: {error}")

    elif sessions:

        history_rows = []

        for session in sessions:
            history_rows.append({
                "Session ID": session.get("id", "N/A"),
                "Candidate": session.get("candidate_name", "N/A"),
                "Target Role": session.get("target_role", "N/A"),
                "Topic": session.get("topic", "N/A"),
                "Difficulty": session.get("difficulty", "N/A"),
                "Mode": session.get("mode", "N/A"),
                "Status": session.get("status", "N/A"),
                "Score": session.get("total_score", 0),
                "Created At": session.get("created_at", "N/A")
            })

        st.dataframe(
            history_rows,
            use_container_width=True,
            hide_index=True
        )

        st.divider()
        st.subheader("View Individual Interview Report")

        session_options = {
            (
                f"Session {session.get('id')} - "
                f"{session.get('topic', 'Unknown')} - "
                f"{session.get('status', 'Unknown').title()}"
            ): session.get("id")
            for session in sessions
            if session.get("id") is not None
        }

        if session_options:

            selected_session = st.selectbox(
                "Select Interview Session",
                list(session_options.keys())
            )

            selected_session_id = session_options[selected_session]

            if st.button("Load Selected Interview Report"):

                try:
                    with st.spinner("Loading interview report..."):
                        response = requests.get(
                            f"{API_URL}/api/v1/interview/sessions/"
                            f"{selected_session_id}/report",
                            timeout=30
                        )

                    if response.status_code == 200:
                        st.session_state.selected_history_report = (
                            response.json()
                        )
                        st.rerun()

                    else:
                        st.error(response.text)

                except requests.RequestException as error:
                    st.error(str(error))

            if st.session_state.selected_history_report:

                report_result = (
                    st.session_state.selected_history_report
                )

                report_data = report_result.get("report", {})

                if report_data.get("session_id") == selected_session_id:

                    display_interview_report(report_result)

                    if report_data.get("status") == "completed":
                        st.divider()
                        display_pdf_download_button(
                            selected_session_id
                        )

    else:
        st.info("No interview sessions found.")


# ==========================================================
# FOOTER
# ==========================================================

st.divider()

st.caption(
    "AI Mock Interview Coach | Version 1.0.0 | "
    "FastAPI | Streamlit | Ollama Qwen 2.5 3B"
)
