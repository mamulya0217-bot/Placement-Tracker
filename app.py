import streamlit as st
import pandas as pd
import db
import analytics_report

st.set_page_config(
    page_title="Placement Tracker",
    page_icon="🎓",
    layout="wide"
)

# Custom Light Teal Theme
st.markdown("""
<style>
    /* Very light teal main background */
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {
        background-color: #EAF3F3;
        color: #133336;
    }

    /* Main content text */
    [data-testid="stAppViewContainer"] h1,
    [data-testid="stAppViewContainer"] h2,
    [data-testid="stAppViewContainer"] h3,
    [data-testid="stAppViewContainer"] h4,
    [data-testid="stAppViewContainer"] p,
    [data-testid="stAppViewContainer"] label,
    [data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"] {
        color: #133336;
    }

    /* Deep teal sidebar */
    [data-testid="stSidebar"] {
        background-color: #133336;
        border-right: 2px solid #367D8A;
    }

    [data-testid="stSidebar"] * {
        color: #FFFFFF;
    }

    /* Metric cards */
    [data-testid="stMetric"] {
        background-color: #DCEBEC;
        border: 1px solid #367D8A;
        border-radius: 16px;
        padding: 20px;
        box-shadow: 0 4px 12px rgba(19, 51, 54, 0.08);
    }

    [data-testid="stMetricValue"],
    [data-testid="stMetricLabel"],
    [data-testid="stMetricDelta"] {
        color: #133336 !important;
    }

    /* Buttons */
    .stButton > button,
    .stFormSubmitButton > button {
        background-color: #285F6B;
        color: #FFFFFF;
        border: 1px solid #285F6B;
        border-radius: 10px;
        font-weight: 600;
        width: 100%;
    }

    .stButton > button:hover,
    .stFormSubmitButton > button:hover {
        background-color: #367D8A;
        border-color: #367D8A;
        color: #FFFFFF;
    }

    /* Header */
    .hero {
        background: linear-gradient(120deg, #133336, #285F6B, #367D8A);
        padding: 30px;
        border: 1px solid #367D8A;
        border-radius: 18px;
        margin-bottom: 20px;
    }

    .hero h1,
    .hero p {
        color: #FFFFFF;
    }

    .hero h1 {
        margin: 0;
        font-size: 38px;
    }

    .hero p {
        margin-bottom: 0;
        font-size: 18px;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #EAF3F3;
    }

    .stTabs [data-baseweb="tab"] {
        background-color: #DCEBEC;
        border-radius: 10px;
        padding: 10px 15px;
        color: #133336;
    }

    .stTabs [aria-selected="true"] {
        background-color: #367D8A;
        color: #FFFFFF;
        border-bottom: 3px solid #133336;
    }

    /* Readiness card */
    .readiness-card {
        background: linear-gradient(120deg, #DCEBEC, #C6DFE1);
        border: 1px solid #367D8A;
        border-left: 6px solid #285F6B;
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 15px;
    }

    .readiness-card h2,
    .readiness-card p {
        color: #133336;
    }

    .readiness-card h2 {
        margin: 0;
    }

    .readiness-card p {
        font-size: 18px;
        margin-bottom: 0;
    }

    /* Form fields */
    [data-testid="stTextInput"] input,
    [data-testid="stTextArea"] textarea,
    [data-testid="stNumberInput"] input {
        background-color: #F7FBFB !important;
        color: #133336 !important;
        border: 1px solid #367D8A !important;
        border-radius: 8px;
    }

    [data-baseweb="select"] > div {
        background-color: #F7FBFB;
        border-color: #367D8A;
        color: #133336;
    }

    /* Expanders */
    [data-testid="stExpander"] {
        background-color: #DCEBEC;
        border: 1px solid #367D8A;
        border-radius: 12px;
    }

    /* Dataframes */
    [data-testid="stDataFrame"] {
        border: 1px solid #367D8A;
        border-radius: 10px;
    }

    /* Dividers */
    hr {
        border-color: #A9C9CC;
    }

    /* Progress bars */
    [data-testid="stProgressBar"] > div > div {
        background-color: #367D8A;
    }

    /* Alerts */
    [data-testid="stAlert"] {
        background-color: #DCEBEC;
        border: 1px solid #367D8A;
        color: #133336;
    }
</style>
""", unsafe_allow_html=True)


# Initialize Database
db.init_db()


# Website Header
st.markdown("""
<div class="hero">
    <h1>🎓 Placement Tracker</h1>
    <p>Track. Prepare. Achieve.</p>
</div>
""", unsafe_allow_html=True)


# Student Profile
with st.sidebar:
    st.title("🎓 Placement Tracker")
    st.divider()
    st.subheader("👤 Student Profile")

    with st.form("profile"):
        usn = st.text_input("USN", placeholder="1TE25CS153")
        name = st.text_input("Student name", placeholder="M AMULYA")
        role = st.text_input(
            "Target role", placeholder="Software Engineer"
        )

        save = st.form_submit_button("Save profile")

    if save:
        if usn.strip() and name.strip() and role.strip():
            db.save_student(usn, name, role)
            st.success("Profile saved successfully!")
        else:
            st.error("Enter all profile fields.")

    people = db.students()

    if not people:
        st.info("Save a student profile to start.")
        st.stop()

    lookup = {p["student_id"]: p for p in people}

    sid = st.selectbox(
        "Select student",
        list(lookup),
        format_func=lambda x: (
            f"{lookup[x]['name']} ({lookup[x]['usn']})"
        )
    )

    st.caption("Target role: " + lookup[sid]["target_role"])


# Navigation Tabs
dashboard, add, history, skill_tab, company_tab, resume_tab, analytics_tab = st.tabs([
    "📊 Dashboard",
    "➕ Add Activity",
    "📋 Preparation History",
    "💻 Skills Tracker",
    "🏢 Company Preparation",
    "📄 Resume Tracker",
    "📈 Analytics & Reports"
])


# Add Activity
with add:
    st.subheader("➕ Add Preparation Activity")

    with st.form("activity", clear_on_submit=True):
        date = st.date_input("Activity date")

        category = st.selectbox(
            "Category",
            ["Aptitude", "Coding", "Technical Skills"]
        )

        topic = st.text_input("Topic")

        duration = st.number_input(
            "Duration (minutes)",
            min_value=1,
            max_value=1440,
            value=30,
            step=1
        )

        score = st.number_input(
            "Score (out of 100)",
            min_value=0,
            max_value=100,
            value=0,
            step=1
        )

        notes = st.text_area("Notes")

        submit = st.form_submit_button("Save activity")

    if submit:
        if topic.strip():
            db.add_activity(
                sid, date, category, topic,
                int(duration), int(score), notes
            )
            st.success("Activity saved successfully!")
        else:
            st.error("Enter a topic.")


# Fetch Activities
records = db.history(sid)


# Preparation History
with history:
    st.subheader("📋 Preparation History")

    if records:
        df = pd.DataFrame(records)

        st.dataframe(
            df[[
                "activity_date",
                "category",
                "topic",
                "duration_minutes",
                "score",
                "notes"
            ]],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No activities yet. Add an activity first.")


# Skills Tracker
with skill_tab:
    st.subheader("💻 Skills Progress Tracker")

    st.write(
        "Track your technical and placement skills. "
        "Update your progress whenever you practise."
    )

    skill_options = [
        "Python", "C", "C++", "Java",
        "SQL", "DSA", "Aptitude", "Web Development"
    ]

    with st.form("skill_form", clear_on_submit=True):
        selected_skill = st.selectbox(
            "Select Skill", skill_options
        )

        proficiency = st.selectbox(
            "Current Proficiency",
            ["Beginner", "Intermediate", "Advanced"]
        )

        progress = st.slider(
            "Skill Progress (%)",
            0, 100, 0, step=5
        )

        practice_minutes = st.number_input(
            "Practice Time (minutes)",
            min_value=0,
            max_value=100000,
            value=30,
            step=15
        )

        skill_notes = st.text_area(
            "Learning Notes",
            placeholder="Example: Completed Python loops and functions."
        )

        skill_submit = st.form_submit_button("Save Skill Progress")

    if skill_submit:
        db.save_skill(
            sid,
            selected_skill,
            proficiency,
            int(progress),
            int(practice_minutes),
            skill_notes
        )

        st.success(f"{selected_skill} progress saved successfully!")

    skill_records = db.skills(sid)

    st.divider()
    st.subheader("📈 Your Skills Overview")

    if skill_records:
        skill_df = pd.DataFrame(skill_records)

        col1, col2, col3 = st.columns(3)

        col1.metric("Skills Tracked", len(skill_df))

        col2.metric(
            "Average Progress",
            f"{skill_df['progress'].mean():.1f}%"
        )

        col3.metric(
            "Total Practice Time",
            f"{int(skill_df['practice_minutes'].sum())} min"
        )

        st.divider()
        st.subheader("Skill-wise Progress")

        for _, skill in skill_df.iterrows():
            st.write(
                f"**{skill['skill_name']}** — "
                f"{skill['proficiency']}"
            )

            st.progress(
                int(skill["progress"]) / 100,
                text=f"{int(skill['progress'])}% completed"
            )

        st.divider()
        st.subheader("📊 Skills Comparison")

        st.bar_chart(
            skill_df.set_index("skill_name")["progress"],
            color="#367D8A"
        )

        st.subheader("📋 Saved Skill Details")

        st.dataframe(
            skill_df[[
                "skill_name",
                "proficiency",
                "progress",
                "practice_minutes",
                "notes",
                "updated_at"
            ]],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info(
            "No skills added yet. Save your first skill progress above."
        )


# Company Preparation Tracker
with company_tab:
    st.subheader("🏢 Company Preparation Tracker")

    st.write(
        "Track companies you are interested in and monitor "
        "your preparation for their recruitment process."
    )

    st.markdown("### ➕ Add New Company")

    with st.form("company_form", clear_on_submit=True):
        company_name = st.text_input(
            "Company Name",
            placeholder="Example: Infosys"
        )

        job_role = st.text_input(
            "Job Role",
            placeholder="Example: Software Engineer"
        )

        required_skills = st.multiselect(
            "Required Skills",
            [
                "Python", "C", "C++", "Java", "SQL",
                "DSA", "Aptitude", "Web Development",
                "DBMS", "OOPS", "Communication"
            ]
        )

        application_status = st.selectbox(
            "Application Status",
            [
                "Interested",
                "Applied",
                "Assessment",
                "Interview",
                "Selected",
                "Rejected"
            ]
        )

        st.write("**Preparation Progress**")

        aptitude_progress = st.slider(
            "Aptitude Preparation (%)",
            0, 100, 0, step=5
        )

        coding_progress = st.slider(
            "Coding Preparation (%)",
            0, 100, 0, step=5
        )

        interview_progress = st.slider(
            "Technical Interview Preparation (%)",
            0, 100, 0, step=5
        )

        company_notes = st.text_area(
            "Notes",
            placeholder="Add company-specific preparation notes."
        )

        company_submit = st.form_submit_button("Save Company")

    if company_submit:
        if company_name.strip() and job_role.strip():
            db.save_company(
                sid,
                company_name,
                job_role,
                ", ".join(required_skills),
                application_status,
                aptitude_progress,
                coding_progress,
                interview_progress,
                company_notes
            )

            st.success(f"{company_name} saved successfully!")
        else:
            st.error("Enter both company name and job role.")

    company_records = db.companies(sid)

    st.divider()
    st.subheader("📋 Your Target Companies")

    if company_records:
        company_df = pd.DataFrame(company_records)

        col1, col2, col3 = st.columns(3)

        col1.metric("Companies Tracked", len(company_df))

        col2.metric(
            "Applications Submitted",
            int((company_df["application_status"] != "Interested").sum())
        )

        col3.metric(
            "Selected",
            int((company_df["application_status"] == "Selected").sum())
        )

        st.divider()

        for company in company_records:
            with st.expander(
                f"🏢 {company['company_name']} — "
                f"{company['application_status']}"
            ):
                st.write(f"**Job Role:** {company['job_role']}")

                st.write(
                    f"**Required Skills:** "
                    f"{company['required_skills'] or 'Not specified'}"
                )

                st.write("**Aptitude Preparation**")
                st.progress(
                    company["aptitude_progress"] / 100,
                    text=f"{company['aptitude_progress']}%"
                )

                st.write("**Coding Preparation**")
                st.progress(
                    company["coding_progress"] / 100,
                    text=f"{company['coding_progress']}%"
                )

                st.write("**Interview Preparation**")
                st.progress(
                    company["interview_progress"] / 100,
                    text=f"{company['interview_progress']}%"
                )

                st.write(f"**Notes:** {company['notes'] or 'No notes'}")

        st.divider()
        st.subheader("✏️ Update Company Progress")

        company_lookup = {
            c["company_id"]: c for c in company_records
        }

        selected_company_id = st.selectbox(
            "Select company to update",
            list(company_lookup),
            format_func=lambda x: company_lookup[x]["company_name"]
        )

        selected_company = company_lookup[selected_company_id]

        status_options = [
            "Interested", "Applied", "Assessment",
            "Interview", "Selected", "Rejected"
        ]

        with st.form("update_company_form"):
            new_status = st.selectbox(
                "Application Status",
                status_options,
                index=status_options.index(
                    selected_company["application_status"]
                )
            )

            new_aptitude = st.slider(
                "Aptitude Progress (%)",
                0, 100,
                int(selected_company["aptitude_progress"]),
                step=5
            )

            new_coding = st.slider(
                "Coding Progress (%)",
                0, 100,
                int(selected_company["coding_progress"]),
                step=5
            )

            new_interview = st.slider(
                "Interview Progress (%)",
                0, 100,
                int(selected_company["interview_progress"]),
                step=5
            )

            new_notes = st.text_area(
                "Update Notes",
                value=selected_company["notes"] or ""
            )

            update_submit = st.form_submit_button("Update Company")

        if update_submit:
            db.update_company(
                selected_company_id,
                sid,
                new_status,
                new_aptitude,
                new_coding,
                new_interview,
                new_notes
            )

            st.success("Company details updated successfully!")
            st.rerun()

        st.divider()
        st.subheader("📊 Company Preparation Comparison")

        chart_data = company_df.set_index("company_name")[
            [
                "aptitude_progress",
                "coding_progress",
                "interview_progress"
            ]
        ].copy()

        chart_data.columns = [
            "Aptitude",
            "Coding",
            "Technical Interview"
        ]

        chart_data = chart_data.clip(lower=0, upper=100)

        st.bar_chart(
            chart_data,
            color=["#367D8A", "#285F6B", "#133336"],
            stack=False
        )

        st.caption(
            "Compare Aptitude, Coding and Technical Interview "
            "preparation across all your target companies."
        )

        st.dataframe(
            company_df[[
                "company_name",
                "job_role",
                "application_status",
                "aptitude_progress",
                "coding_progress",
                "interview_progress"
            ]],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info(
            "No companies added yet. Add your first target company above."
        )


# Resume Tracker
with resume_tab:
    st.subheader("📄 Resume Tracker")

    st.write(
        "Manage your resume, track completed sections and "
        "identify areas that need improvement."
    )

    # Get previously saved resume
    resume = db.get_resume(sid)

    if resume:
        default_completion = int(resume["completion"])
        default_skills = resume["technical_skills"] or ""
        default_projects = resume["projects"] or ""
        default_certifications = resume["certifications"] or ""
        default_achievements = resume["achievements"] or ""
        default_improvements = resume["improvements"] or ""
    else:
        default_completion = 0
        default_skills = ""
        default_projects = ""
        default_certifications = ""
        default_achievements = ""
        default_improvements = ""

    # Resume Completion
    st.markdown("### 🎯 Resume Completion")

    st.metric(
        "Current Resume Progress",
        f"{default_completion}%"
    )

    st.progress(
        default_completion / 100,
        text=f"{default_completion}% completed"
    )

    st.divider()

    # Resume Details Form
    st.markdown("### ✏️ Add or Update Resume Details")

    with st.form("resume_form"):
        completion = st.slider(
            "Resume Completion (%)",
            0, 100,
            default_completion,
            step=5
        )

        technical_skills = st.text_area(
            "Technical Skills",
            value=default_skills,
            placeholder="Example: Python, C, C++, SQL, HTML, CSS, JavaScript"
        )

        projects = st.text_area(
            "Projects",
            value=default_projects,
            placeholder="Example: MediStock - Pharmacy Management System"
        )

        certifications = st.text_area(
            "Certifications",
            value=default_certifications,
            placeholder="Enter your completed certifications."
        )

        achievements = st.text_area(
            "Achievements",
            value=default_achievements,
            placeholder="Enter your academic or other achievements."
        )

        improvements = st.text_area(
            "Areas to Improve",
            value=default_improvements,
            placeholder="Example: Improve DSA, add more projects, practise interviews."
        )

        resume_submit = st.form_submit_button("Save Resume Details")

    if resume_submit:
        db.save_resume(
            sid,
            completion,
            technical_skills,
            projects,
            certifications,
            achievements,
            improvements
        )

        st.success("Resume details saved successfully!")
        st.rerun()

    # Saved Resume Overview
    st.divider()
    st.markdown("### 📋 Saved Resume Overview")

    if resume:
        latest_resume = db.get_resume(sid)

        col1, col2 = st.columns(2)

        col1.metric(
            "Resume Completion",
            f"{latest_resume['completion']}%"
        )

        col2.metric(
            "Last Updated",
            latest_resume["updated_at"]
        )

        st.markdown("#### 💻 Technical Skills")
        st.write(
            latest_resume["technical_skills"] or "Not added yet."
        )

        st.markdown("#### 🚀 Projects")
        st.write(
            latest_resume["projects"] or "Not added yet."
        )

        st.markdown("#### 🏅 Certifications")
        st.write(
            latest_resume["certifications"] or "Not added yet."
        )

        st.markdown("#### 🌟 Achievements")
        st.write(
            latest_resume["achievements"] or "Not added yet."
        )

        st.markdown("#### 📈 Areas to Improve")
        st.write(
            latest_resume["improvements"] or "Not added yet."
        )

    else:
        st.info(
            "No resume details saved yet. Fill in the form above "
            "and click Save Resume Details."
        )


# Dashboard
with dashboard:
    st.subheader("📊 Preparation Dashboard")

    st.write(f"Welcome, {lookup[sid]['name']}!")
    st.caption("Track your placement preparation progress.")

    if not records:
        st.info("Add an activity to see your dashboard.")

    else:
        df = pd.DataFrame(records)

        total = int(df["duration_minutes"].sum())
        average_score = float(df["score"].mean())

        a, b, c = st.columns(3)

        a.metric("Total Activities", len(df))
        b.metric("Total Minutes", total)
        c.metric("Average Score", f"{average_score:.1f}/100")

        st.divider()

        # Placement Readiness Score
        st.subheader("🎯 Placement Readiness Score")

        target_minutes = 600
        time_progress = min(total / target_minutes, 1.0)

        readiness = (
            average_score * 0.70
            + time_progress * 100 * 0.30
        )

        readiness = round(readiness, 1)

        if readiness >= 80:
            level = "Highly Ready"
            emoji = "🏆"
            tip = "Excellent progress! Practice mock interviews."

        elif readiness >= 60:
            level = "Ready"
            emoji = "🟢"
            tip = "Continue solving coding and aptitude problems."

        elif readiness >= 40:
            level = "Developing"
            emoji = "📈"
            tip = "Improve your scores and increase practice time."

        else:
            level = "Beginner"
            emoji = "🌱"
            tip = "Start practising regularly across all categories."

        st.markdown(f"""
        <div class="readiness-card">
            <h2>{readiness}%</h2>
            <p>{emoji} Readiness Level: <b>{level}</b></p>
        </div>
        """, unsafe_allow_html=True)

        st.progress(
            min(readiness / 100, 1.0),
            text=f"Placement Readiness: {readiness}%"
        )

        st.write("**Preparation Time Target**")

        st.progress(
            time_progress,
            text=f"{total} / {target_minutes} minutes"
        )

        st.subheader("💡 Improvement Suggestions")
        st.info(tip)

        if total < target_minutes:
            remaining = target_minutes - total
            st.write(
                f"⏱️ Practice for {remaining} more minutes "
                "to complete your preparation time target."
            )

        if average_score < 80:
            st.write(
                "📚 Aim for an average activity score "
                "of at least 80/100."
            )

        st.divider()
        st.subheader("⏱️ Time by Category")

        category_data = (
            df.groupby("category")["duration_minutes"].sum()
        )

        st.bar_chart(category_data, color="#367D8A")

        st.divider()
        st.subheader("📈 Weekly Preparation Time")

        df["week"] = (
            pd.to_datetime(df["activity_date"])
            .dt.to_period("W-SUN")
            .dt.start_time
        )

        weekly = (
            df.groupby("week")["duration_minutes"]
            .sum()
            .sort_index()
        )

        st.line_chart(weekly, color="#285F6B")

    # Skills Summary
    dashboard_skills = db.skills(sid)

    st.divider()
    st.subheader("💻 Skills Progress Summary")

    if dashboard_skills:
        skill_summary = pd.DataFrame(dashboard_skills)

        st.metric(
            "Average Skills Progress",
            f"{skill_summary['progress'].mean():.1f}%"
        )

        st.bar_chart(
            skill_summary.set_index("skill_name")["progress"],
            color="#367D8A"
        )
    else:
        st.info("Start tracking your skills in the Skills Tracker tab.")

    # Company Summary
    dashboard_companies = db.companies(sid)

    st.divider()
    st.subheader("🏢 Company Preparation Summary")

    if dashboard_companies:
        company_summary = pd.DataFrame(dashboard_companies)

        col1, col2 = st.columns(2)

        col1.metric("Companies Tracked", len(company_summary))

        col2.metric(
            "Selected",
            int(
                (company_summary["application_status"] == "Selected").sum()
            )
        )

        st.dataframe(
            company_summary[[
                "company_name",
                "application_status",
                "job_role"
            ]],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Add companies in the Company Preparation tab.")

    # Resume Summary
    dashboard_resume = db.get_resume(sid)

    st.divider()
    st.subheader("📄 Resume Progress Summary")

    if dashboard_resume:
        st.metric(
            "Resume Completion",
            f"{dashboard_resume['completion']}%"
        )

        st.progress(
            dashboard_resume["completion"] / 100
        )

        st.caption(
            f"Last updated: {dashboard_resume['updated_at']}"
        )
    else:
        st.info("Start tracking your resume in the Resume Tracker tab.")


# Placement Analytics & Reports
with analytics_tab:
    analytics_report.render(sid, lookup[sid])
