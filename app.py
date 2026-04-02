import streamlit as st
import PyPDF2
import pandas as pd
import os

# -------------------------------
# 📌 SESSION STORAGE
# -------------------------------
if "users" not in st.session_state:
    st.session_state.users = {}

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "current_user" not in st.session_state:
    st.session_state.current_user = ""

if "notification" not in st.session_state:
    st.session_state.notification = ""

# -------------------------------
# 📌 LOAD OR CREATE DATASET
# -------------------------------
if os.path.exists("jobs.csv"):
    jobs_df = pd.read_csv("jobs.csv")
else:
    jobs_df = pd.DataFrame({
        "role": [
            "Python Developer",
            "Web Developer",
            "ML Engineer",
            "Data Analyst",
            "Java Developer"
        ],
        "skills": [
            "python,sql,django",
            "html,css,javascript,react",
            "python,machine learning,data analysis",
            "sql,excel,python,data analysis",
            "java,spring,sql"
        ],
        "experience": [2, 1, 3, 2, 2]
    })

# -------------------------------
# 📌 PDF TEXT EXTRACTION
# -------------------------------
def extract_text_from_pdf(file):
    text = ""
    pdf_reader = PyPDF2.PdfReader(file)
    for page in pdf_reader.pages:
        if page.extract_text():
            text += page.extract_text()
    return text.lower()

# -------------------------------
# 📌 SKILL EXTRACTION
# -------------------------------
def extract_skills(text):
    skill_list = [
        "python", "java", "c", "c++", "sql", "html", "css", "javascript",
        "machine learning", "ai", "data analysis", "react", "node",
        "django", "excel", "spring"
    ]
    return [skill for skill in skill_list if skill in text]

# -------------------------------
# 📌 MATCH SKILLS
# -------------------------------
def match_skills(candidate_skills, required_skills):
    matched = list(set(candidate_skills) & set(required_skills))
    missing = list(set(required_skills) - set(candidate_skills))
    return matched, missing

# -------------------------------
# 📌 SCORE
# -------------------------------
def calculate_score(matched, total):
    if total == 0:
        return 0
    return (len(matched) / total) * 100

# -------------------------------
# 📌 LABEL
# -------------------------------
def get_label(score):
    if score > 70:
        return "Highly Suitable"
    elif score >= 40:
        return "Moderate"
    else:
        return "Not Suitable"

# -------------------------------
# 📌 INTERVIEW EVALUATION
# -------------------------------
def evaluate_interview(answers):
    keywords = ["python", "project", "experience", "team", "problem"]
    score = 0
    for ans in answers:
        for word in keywords:
            if word in ans.lower():
                score += 1
    return min(score * 5, 100)

# -------------------------------
# 🌐 UI
# -------------------------------
st.title("💼 Smart Hiring System")

menu = st.sidebar.selectbox("Navigation", [
    "Home",
    "Register/Login",
    "Recruiter Dashboard",
    "Candidate Dashboard",
    "Mock Interview"
])

# -------------------------------
# 🏠 HOME
# -------------------------------
if menu == "Home":
    st.write("Welcome to Smart Hiring System 🤖")

# -------------------------------
# 🔐 LOGIN / REGISTER
# -------------------------------
elif menu == "Register/Login":
    st.header("Authentication")

    choice = st.radio("Select", ["Login", "Register"])

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if choice == "Register":
        if st.button("Register"):
            st.session_state.users[username] = password
            st.success("Registered Successfully")

    else:
        if st.button("Login"):
            if username in st.session_state.users and st.session_state.users[username] == password:
                st.session_state.logged_in = True
                st.session_state.current_user = username
                st.success(f"Welcome {username}")
            else:
                st.error("Invalid Credentials")

# -------------------------------
# 👨‍💼 RECRUITER DASHBOARD
# -------------------------------
elif menu == "Recruiter Dashboard":
    st.header("Recruiter Dashboard")

    job_role = st.selectbox("Select Job Role", jobs_df["role"])

    selected_job = jobs_df[jobs_df["role"] == job_role].iloc[0]
    required_skills = [s.strip().lower() for s in selected_job["skills"].split(",")]

    st.write("Required Skills:", required_skills)

    uploaded_files = st.file_uploader("Upload Resumes", type=["pdf"], accept_multiple_files=True)

    if st.button("Analyze Candidates"):
        results = []

        for file in uploaded_files:
            text = extract_text_from_pdf(file)
            skills = extract_skills(text)

            matched, missing = match_skills(skills, required_skills)
            score = calculate_score(matched, len(required_skills))
            label = get_label(score)

            results.append({
                "Candidate": file.name,
                "Score (%)": round(score, 2),
                "Matched": ", ".join(matched),
                "Missing": ", ".join(missing),
                "Label": label
            })

        df = pd.DataFrame(results).sort_values(by="Score (%)", ascending=False)
        st.dataframe(df)

        csv = df.to_csv(index=False)
        st.download_button("Download CSV", csv, "results.csv")

    # Interview Scheduling
    st.subheader("Interview Scheduling")

    cname = st.text_input("Candidate Name")
    date = st.date_input("Date")
    time = st.time_input("Time")

    if st.button("Schedule"):
        st.success(f"Interview scheduled for {cname}")
        st.session_state.notification = f"Interview on {date} at {time}"

# -------------------------------
# 👩‍🎓 CANDIDATE DASHBOARD
# -------------------------------
elif menu == "Candidate Dashboard":
    st.header("Candidate Dashboard")

    if not st.session_state.logged_in:
        st.warning("Please login first")
    else:
        st.write(f"Welcome {st.session_state.current_user}")

        # Job Search
        st.subheader("Available Jobs")

        for i, row in jobs_df.iterrows():
            st.write(f"Role: {row['role']}")
            st.write(f"Skills: {row['skills']}")

            if st.button(f"Apply {row['role']}"):
                st.success(f"Applied for {row['role']}")
                st.session_state.notification = f"Applied for {row['role']}"

        # Resume Match
        st.subheader("Resume Match")

        resume = st.file_uploader("Upload Resume", type=["pdf"])

        if st.button("Check Score"):
            if resume:
                text = extract_text_from_pdf(resume)
                skills = extract_skills(text)

                sample = ["python", "sql", "machine learning"]
                matched, missing = match_skills(skills, sample)
                score = calculate_score(matched, len(sample))

                st.write("Score:", score)
                st.progress(int(score))

        # Notifications
        st.subheader("Notifications")

        if st.session_state.notification:
            st.info(st.session_state.notification)
        else:
            st.write("No notifications")

# -------------------------------
# 🎤 MOCK INTERVIEW
# -------------------------------
elif menu == "Mock Interview":
    st.header("Mock Interview")

    questions = [
        "Tell me about yourself",
        "Explain your project",
        "What is Machine Learning?",
        "How do you handle teamwork?",
        "What are your strengths?"
    ]

    answers = []

    for i, q in enumerate(questions):
        ans = st.text_area(f"Q{i+1}: {q}")
        answers.append(ans)

    if st.button("Submit"):
        score = evaluate_interview(answers)

        st.write("Score:", score)
        st.progress(score)

        if score > 70:
            st.success("Good")
        elif score >= 40:
            st.warning("Average")
        else:
            st.error("Improve")
