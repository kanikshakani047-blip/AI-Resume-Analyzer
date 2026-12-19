
import streamlit as st
import PyPDF2
import docx
import re

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)
# ---------------- LOGIN PAGE ----------------

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:

    st.title("🔐 AI Resume Analyzer")
    st.subheader("Welcome Back!")

    st.write("Please login to continue.")

    username = st.text_input("👤 Username")

    password = st.text_input(
        "🔑 Password",
        type="password"
    )

    if st.button("Login", use_container_width=True):

        if username == "admin" and password == "1234":

            st.session_state.logged_in = True
            st.success("Login Successful!")
            st.rerun()

        else:
            st.error("Invalid Username or Password")

    st.stop()

# ---------------- LOGOUT ----------------

if st.sidebar.button("🚪 Logout"):
    st.session_state.logged_in = False
    st.rerun()
# ---------------- PROFESSIONAL DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #eef2ff, #fdf2f8);
}
.block-container {
    padding-top: 2rem;
    max-width: 1100px;
}
.main-title {
    background: linear-gradient(90deg, #4f46e5, #9333ea);
    padding: 25px;
    border-radius: 15px;
    color: white;
    text-align: center;
    font-size: 35px;
    font-weight: bold;
}
.subtitle {
    text-align: center;
    color: #475569;
    font-size: 17px;
}
.result-card {
    background: white;
    padding: 20px;
    border-radius: 15px;
    border-left: 6px solid #6366f1;
    margin-bottom: 15px;
}
.skill {
    display: inline-block;
    background: #dcfce7;
    color: #166534;
    padding: 8px 14px;
    border-radius: 20px;
    margin: 5px;
    font-weight: bold;
}
.missing {
    display: inline-block;
    background: #ffedd5;
    color: #9a3412;
    padding: 8px 14px;
    border-radius: 20px;
    margin: 5px;
    font-weight: bold;
}
.stButton > button {
    background: linear-gradient(90deg, #2563eb, #7c3aed);
    color: white;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

st.markdown(
    '<div class="main-title">📄 AI Resume Analyzer</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="subtitle">Smart Resume Analysis & Job Matching System</p>',
    unsafe_allow_html=True
)
# ---------------- DASHBOARD DESIGN ----------------

st.markdown("---")
st.markdown("## 🏠 Welcome to Your Dashboard")

st.write(
    "Analyze your resume, check job matching "
    "and improve your career opportunities."
)

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("📄 Resume Analysis", use_container_width=True):
        st.session_state.dashboard_page = "Resume Analysis"

with col2:
    if st.button("🎯 ATS Analysis", use_container_width=True):
        st.session_state.dashboard_page = "ATS Analysis"

with col3:
    if st.button("💼 Job Matching", use_container_width=True):
        st.session_state.dashboard_page = "Job Matching"

if "dashboard_page" not in st.session_state:
    st.session_state.dashboard_page = ""


results = st.session_state.get("analysis_results")

if st.session_state.dashboard_page == "Resume Analysis":
    st.markdown("## 📄 Resume Analysis")

    if results:
        st.metric("Resume Score", f'{results["resume_score"]}/100')
        st.write("Skills Found:", ", ".join(results["found_skills"]))
        st.write("Skills Missing:", ", ".join(results["missing_skills"]))
    else:
        st.info("Please analyze your resume first.")

elif st.session_state.dashboard_page == "ATS Analysis":
    st.markdown("## 🎯 ATS Keyword Analysis")

    if results:
        st.metric("ATS Score", f'{results["ats_score"]}%')
        st.write("Keywords Found:", ", ".join(results["found_keywords"]))
        st.write("Keywords Missing:", ", ".join(results["missing_keywords"]))
    else:
        st.info("Please analyze your resume first.")

elif st.session_state.dashboard_page == "Job Matching":
    st.markdown("## 💼 Job Matching")

    if results:
        st.metric("Job Match Percentage", f'{results["match_score"]}%')
        st.write("Matching Skills:", ", ".join(results["matched"]))
        st.write("Missing Job Skills:", ", ".join(results["job_missing"]))
    else:
        st.info("Please analyze your resume first.")

# ---------------- SKILL DATABASE ----------------

SKILL_ALIASES = {
    "Python": ["python"],
    "Java": ["java"],
    "C++": ["c++", "cpp"],
    "C": ["c", "c programming"],
    "SQL": ["sql"],
    "MySQL": ["mysql", "my sql"],
    "HTML": ["html"],
    "CSS": ["css"],
    "JavaScript": ["javascript", "java script", "js"],
    "Machine Learning": ["machine learning", "ml"],
    "Data Science": ["data science"],
    "Communication": ["communication"],
    "Leadership": ["leadership"],
    "Excel": ["excel", "microsoft excel"],
    "Git": ["git"],
    "GitHub": ["github", "git hub"],
    "AWS": ["aws", "amazon web services"],
    "Problem Solving": ["problem solving", "problem-solving"],
    "Responsive Web Design": ["responsive web design"],
    "Flask": ["flask"],
    "Streamlit": ["streamlit"]
}

# ---------------- TEXT MATCHING ----------------

def skill_exists(text, skill):

    # Match words even if PDF extraction inserts spaces
    # Example: P y t h o n = Python

    words = skill.lower().split()

    pattern_parts = []

    for word in words:
        pattern_parts.append(
            r"\s*".join(re.escape(char) for char in word)
        )

    pattern = (
        r"(?<![a-z0-9])"
        + r"\s+".join(pattern_parts)
        + r"(?![a-z0-9])"
    )

    return bool(re.search(pattern, text.lower()))


def detect_skills(text):

    found = []

    for skill, aliases in SKILL_ALIASES.items():

        for alias in aliases:

            if skill_exists(text, alias):
                found.append(skill)
                break

    return found


# ---------------- EXTRACT RESUME TEXT ----------------

def extract_text(file):

    text = ""

    try:

        file.seek(0)

        if file.name.lower().endswith(".pdf"):

            reader = PyPDF2.PdfReader(file)

            for page in reader.pages:
                text += (page.extract_text() or "") + "\n"

        elif file.name.lower().endswith(".docx"):

            document = docx.Document(file)

            for para in document.paragraphs:
                text += para.text + "\n"

            for table in document.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text += cell.text + "\n"

        elif file.name.lower().endswith(".txt"):

            text = file.read().decode(
                "utf-8", errors="ignore"
            )

    except Exception as e:

        st.error(f"Resume extraction error: {e}")

        return ""

    return text


# ---------------- UPLOAD SECTION ----------------

st.markdown("### 📤 Upload Your Resume")

uploaded_file = st.file_uploader(
    "Choose your Resume",
    type=["pdf", "docx", "txt"]
)

st.markdown("### 💼 Job Description")

job_description = st.text_area(
    "Paste the job description here",
    placeholder="Enter job requirements and skills...",
    height=180
)


# ---------------- ANALYSIS ----------------

if uploaded_file is not None:

    st.success("✅ Resume uploaded successfully!")

    if st.button(
        "🚀 Analyze My Resume",
        use_container_width=True
    ):

        with st.spinner("🔍 Analyzing your resume..."):

            resume_text = extract_text(uploaded_file)

            if not resume_text.strip():

                st.error(
                    "Unable to extract text. "
                    "Please upload a text-based PDF or DOCX."
                )

                st.stop()

            # Detect resume skills
            found_skills = detect_skills(resume_text)

            all_skills = list(SKILL_ALIASES.keys())

            missing_skills = [
                skill for skill in all_skills
                if skill not in found_skills
            ]

            # Overall keyword coverage
            resume_score = round(
                len(found_skills) / len(all_skills) * 100
            )

            # ---------------- JOB MATCHING ----------------

            required_skills = []

            if job_description.strip():

                required_skills = detect_skills(
                    job_description
                )

            matched = [
                skill for skill in required_skills
                if skill in found_skills
            ]

            job_missing = [
                skill for skill in required_skills
                if skill not in found_skills
            ]

            if required_skills:

                match_score = round(
                    len(matched) / len(required_skills) * 100
                )

            else:

                match_score = 0

            # ---------------- DASHBOARD ----------------

            st.markdown("---")

            st.markdown(
                "## 📊 Resume Analysis Dashboard"
            )

            col1, col2, col3 = st.columns(3)

            with col1:

                st.metric(
                    "🎯 Resume Score",
                    f"{resume_score}/100"
                )

            with col2:

                st.metric(
                    "✅ Skills Found",
                    len(found_skills)
                )

            with col3:

                st.metric(
                    "📚 Skills Missing",
                    len(missing_skills)
                )

            st.caption(
                "Resume Score measures coverage of the "
                "system's skill database."
            )

            # ---------------- PERFORMANCE ----------------

            st.markdown("### 🌈 Resume Performance")

            st.progress(resume_score / 100)

            if resume_score >= 70:

                st.success(
                    "🌟 Excellent keyword coverage!"
                )

            elif resume_score >= 40:

                st.warning(
                    "⚡ Good start! Keep improving your skills."
                )

            else:

                st.info(
                    "💡 Add more relevant skills that you actually possess."
                )

            # ---------------- FOUND SKILLS ----------------

            st.markdown("---")

            st.markdown("### 🟢 Skills Found")

            if found_skills:

                skill_html = "".join(
                    f'<span class="skill">{skill}</span>'
                    for skill in found_skills
                )

                st.markdown(
                    skill_html,
                    unsafe_allow_html=True
                )

            else:

                st.warning("No matching skills found.")

            # ---------------- MISSING SKILLS ----------------

            st.markdown("### 🟠 Skills to Improve")

            if missing_skills:

                missing_html = "".join(
                    f'<span class="missing">{skill}</span>'
                    for skill in missing_skills
                )

                st.markdown(
                    missing_html,
                    unsafe_allow_html=True
                )

            else:

                st.success("All database skills detected!")

            # ---------------- JOB MATCHING ----------------

            st.markdown("---")

            st.markdown(
                "## 💼 Job Description Matching"
            )

            if required_skills:

                st.metric(
                    "Job Match Percentage",
                    f"{match_score}%"
                )

                st.progress(match_score / 100)

                if match_score >= 70:

                    st.success("🎉 Good Job Match!")

                elif match_score >= 40:

                    st.warning("👍 Moderate Job Match")

                else:

                    st.error("⚠️ Low Job Match")

                st.markdown("#### ✅ Matching Skills")

                if matched:

                    st.write(", ".join(matched))

                else:

                    st.write("No matching skills.")

                st.markdown("#### ❌ Missing Job Skills")

                if job_missing:

                    st.write(", ".join(job_missing))

                else:

                    st.success(
                        "All recognized job skills matched!"
                    )

            else:

                st.info(
                    "Enter a job description containing "
                    "recognized skills to calculate matching."
                )
                        
            # ---------------- ATS KEYWORD ANALYSIS ----------------

            st.markdown("---")
            st.subheader("📊 ATS Keyword Analysis")

            ats_keywords = [
                "HTML",
                "CSS",
                "JavaScript",
                "Python",
                "Java",
                "SQL",
                "MySQL",
                "Git",
                "GitHub",
                "Responsive Web Design",
                "Problem Solving",
                "Communication",
                "Internship",
                "Projects",
                "Education",
                "Web Development"
            ]

            resume_lower = resume_text.lower()

            found_keywords = []
            missing_keywords = []

            for keyword in ats_keywords:
                if skill_exists(resume_text, keyword):
                    found_keywords.append(keyword)
                else:
                    missing_keywords.append(keyword)
            ats_score = int(
                (len(found_keywords) / len(ats_keywords)) * 100
            )
            # Save analysis results
            st.session_state.analysis_results = {
                "resume_score": resume_score,
                "found_skills": found_skills,
                "missing_skills": missing_skills,
                "match_score": match_score,
                "matched": matched,
                "job_missing": job_missing,
                "ats_score": ats_score,
                "found_keywords": found_keywords,
                "missing_keywords": missing_keywords
}

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("ATS Score", f"{ats_score}%")

            with col2:
                st.metric("Keywords Found", len(found_keywords))

            with col3:
                st.metric("Keywords Missing", len(missing_keywords))

            st.progress(ats_score / 100)

            st.write("✅ **Keywords Found:**")
            st.write(", ".join(found_keywords))

            st.write("❌ **Missing Keywords:**")
            st.write(", ".join(missing_keywords))

            # ---------------- SUGGESTIONS ----------------

            st.markdown("---")

            st.markdown(
                "## 💡 Improvement Suggestions"
            )

            if job_missing:

                st.markdown(
                    '<div class="result-card">'
                    '🟠 <b>Technical Skills:</b> '
                    + ", ".join(job_missing)
                    + ' are not detected in your resume. '
                    'Add them only if you have those skills.'
                    '</div>',
                    unsafe_allow_html=True
                )

            if not re.search(r"\bproject", resume_text, re.I):

                st.info(
                    "🔵 Projects: Add academic or personal projects."
                )

            if not re.search(
                r"\b(internship|experience|intern)\b",
                resume_text,
                re.I
            ):

                st.info(
                    "🟣 Experience: Include internships or work experience."
                )

            if not re.search(
                r"\b(education|bachelor|degree|college)\b",
                resume_text,
                re.I
            ):

                st.info(
                    "🟢 Education: Add your educational qualifications."
                )

            if not re.search(
                r"\b(github|git hub)\b",
                resume_text,
                re.I
            ):

                st.info(
                    "🔗 GitHub: Add your project repository link."
                )

            # ---------------- EXTRACTED TEXT ----------------

            with st.expander(
                "📄 View Extracted Resume Text"
            ):

                st.text_area(
                    "Resume Content",
                    resume_text,
                    height=250
                )

            st.markdown("---")

            st.success(
                "🎉 Resume Analysis Completed Successfully!"
            )
            # ---------------- DOWNLOAD PDF REPORT ----------------

            from reportlab.lib.pagesizes import A4
            from reportlab.pdfgen import canvas
            from io import BytesIO

            pdf_buffer = BytesIO()

            pdf = canvas.Canvas(pdf_buffer, pagesize=A4)

            pdf.setFont("Helvetica-Bold", 18)
            pdf.drawString(50, 800, "AI Resume Analysis Report")

            pdf.setFont("Helvetica", 12)
            pdf.drawString(50, 760, f"Resume Score: {resume_score}/100")
            pdf.drawString(50, 735, f"Job Match: {match_score}%")
            pdf.drawString(50, 710, f"ATS Score: {ats_score}%")

            pdf.drawString(50, 670, "Skills Found:")
            pdf.drawString(50, 650, ", ".join(found_skills))

            pdf.drawString(50, 610, "Missing Job Skills:")
            pdf.drawString(50, 590, ", ".join(job_missing))

            pdf.drawString(50, 550, "ATS Keywords Found:")
            pdf.drawString(50, 530, ", ".join(found_keywords))

            pdf.drawString(50, 490, "Improvement Suggestions:")
            pdf.drawString(50, 470, ", ".join(job_missing))

            pdf.save()

            st.download_button(
                label="📥 Download Analysis Report",
                data=pdf_buffer.getvalue(),
                file_name="AI_Resume_Analysis_Report.pdf",
                mime="application/pdf"
            )
            st.caption(
                "Note: This is a rule-based keyword analysis, "
                "not a professional ATS evaluation. "
                "Scores are indicative, not hiring predictions."
            )
