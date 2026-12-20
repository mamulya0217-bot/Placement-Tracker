import io
from datetime import datetime

import pandas as pd
import streamlit as st
import db

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    KeepTogether
)


def _safe(value):
    if value is None or str(value).strip() == "":
        return "Not added"
    return str(value)


def _readiness(records):
    if not records:
        return 0.0, "Beginner", 0, 0.0

    df = pd.DataFrame(records)
    total_minutes = int(df["duration_minutes"].fillna(0).sum())
    average_score = float(df["score"].fillna(0).mean())
    time_progress = min(total_minutes / 600, 1.0)
    score = round(average_score * 0.70 + time_progress * 100 * 0.30, 1)

    if score >= 80:
        level = "Highly Ready"
    elif score >= 60:
        level = "Ready"
    elif score >= 40:
        level = "Developing"
    else:
        level = "Beginner"

    return score, level, total_minutes, average_score


def _make_pdf(student, records, skills, companies, resume):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="ReportTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#133336"),
        alignment=TA_CENTER,
        fontSize=20,
        leading=25,
        spaceAfter=5,
    ))
    styles.add(ParagraphStyle(
        name="Section",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#285F6B"),
        fontSize=13,
        leading=17,
        spaceBefore=12,
        spaceAfter=6,
    ))
    styles.add(ParagraphStyle(
        name="SmallBody",
        parent=styles["BodyText"],
        fontSize=8.5,
        leading=12,
    ))

    story = [
        Paragraph("PLACEMENT PREPARATION REPORT", styles["ReportTitle"]),
        Paragraph(
            "Generated on " + datetime.now().strftime("%d %B %Y, %I:%M %p"),
            styles["SmallBody"],
        ),
        Spacer(1, 8),
    ]

    student_data = [
        ["Student Name", _safe(student.get("name"))],
        ["USN", _safe(student.get("usn"))],
        ["Target Role", _safe(student.get("target_role"))],
    ]
    profile_table = Table(student_data, colWidths=[42 * mm, 125 * mm])
    profile_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E8F1F2")),
        ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#133336")),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#C5DDE0")),
        ("PADDING", (0, 0), (-1, -1), 7),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.extend([profile_table, Spacer(1, 8)])

    readiness, level, total_minutes, average_score = _readiness(records)
    story.append(Paragraph("1. Overall Preparation", styles["Section"]))
    overview = [
        ["Metric", "Result"],
        ["Total activities", str(len(records))],
        ["Total preparation time", f"{total_minutes} minutes ({total_minutes / 60:.1f} hours)"],
        ["Average activity score", f"{average_score:.1f}/100" if records else "No activity data"],
        ["Placement readiness", f"{readiness}% - {level}"],
        ["Time target", f"{min(total_minutes, 600)} / 600 minutes"],
    ]
    table = Table(overview, colWidths=[75 * mm, 92 * mm], repeatRows=1)
    table.setStyle(_table_style())
    story.extend([table, Spacer(1, 5)])

    story.append(Paragraph("2. Preparation Activity Details", styles["Section"]))
    if records:
        activity_rows = [["Date", "Category", "Topic", "Minutes", "Score"]]
        for item in records:
            activity_rows.append([
                _safe(item.get("activity_date")),
                _safe(item.get("category")),
                Paragraph(_safe(item.get("topic")), styles["SmallBody"]),
                str(item.get("duration_minutes", 0)),
                str(item.get("score", 0)),
            ])
        table = Table(
            activity_rows,
            colWidths=[25 * mm, 30 * mm, 70 * mm, 20 * mm, 22 * mm],
            repeatRows=1,
        )
        table.setStyle(_table_style())
        story.append(table)
    else:
        story.append(Paragraph("No preparation activities recorded.", styles["BodyText"]))

    story.append(Paragraph("3. Skills Progress", styles["Section"]))
    if skills:
        skill_rows = [["Skill", "Proficiency", "Progress", "Practice (min)"]]
        for item in skills:
            skill_rows.append([
                _safe(item.get("skill_name")),
                _safe(item.get("proficiency")),
                f"{int(item.get('progress', 0))}%",
                str(int(item.get("practice_minutes", 0))),
            ])
        table = Table(skill_rows, colWidths=[48 * mm, 42 * mm, 32 * mm, 45 * mm], repeatRows=1)
        table.setStyle(_table_style())
        story.append(table)
        avg_progress = sum(int(x.get("progress", 0)) for x in skills) / len(skills)
        story.append(Spacer(1, 4))
        story.append(Paragraph(
            f"Average tracked skill progress: {avg_progress:.1f}%",
            styles["SmallBody"],
        ))
    else:
        story.append(Paragraph("No skills have been tracked yet.", styles["BodyText"]))

    story.append(Paragraph("4. Company Preparation", styles["Section"]))
    if companies:
        company_rows = [[
            "Company", "Role", "Status", "Aptitude", "Coding", "Interview"
        ]]
        for item in companies:
            company_rows.append([
                Paragraph(_safe(item.get("company_name")), styles["SmallBody"]),
                Paragraph(_safe(item.get("job_role")), styles["SmallBody"]),
                Paragraph(_safe(item.get("application_status")), styles["SmallBody"]),
                f"{int(item.get('aptitude_progress', 0))}%",
                f"{int(item.get('coding_progress', 0))}%",
                f"{int(item.get('interview_progress', 0))}%",
            ])
        table = Table(
            company_rows,
            colWidths=[35 * mm, 37 * mm, 30 * mm, 21 * mm, 20 * mm, 24 * mm],
            repeatRows=1,
        )
        table.setStyle(_table_style(font_size=7.5))
        story.append(table)
        selected_count = sum(
            1 for x in companies if x.get("application_status") == "Selected"
        )
        story.append(Spacer(1, 4))
        story.append(Paragraph(
            f"Companies tracked: {len(companies)} | Selected: {selected_count}",
            styles["SmallBody"],
        ))
    else:
        story.append(Paragraph("No companies have been added yet.", styles["BodyText"]))

    story.append(Paragraph("5. Resume Progress", styles["Section"]))
    if resume:
        resume_rows = [
            ["Resume completion", f"{int(resume.get('completion', 0))}%"],
            ["Last updated", _safe(resume.get("updated_at"))],
            ["Technical skills", _safe(resume.get("technical_skills"))],
            ["Projects", _safe(resume.get("projects"))],
            ["Certifications", _safe(resume.get("certifications"))],
            ["Achievements", _safe(resume.get("achievements"))],
            ["Areas to improve", _safe(resume.get("improvements"))],
        ]
        table = Table(
            [
                [Paragraph(str(a), styles["SmallBody"]),
                 Paragraph(str(b), styles["SmallBody"])]
                for a, b in resume_rows
            ],
            colWidths=[42 * mm, 125 * mm],
        )
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E8F1F2")),
            ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#133336")),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#C5DDE0")),
            ("PADDING", (0, 0), (-1, -1), 6),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))
        story.append(table)
    else:
        story.append(Paragraph("No resume details have been saved yet.", styles["BodyText"]))

    story.extend([
        Spacer(1, 14),
        Paragraph(
            "This report summarizes the records saved in your Placement Tracker. "
            "Keep practising consistently and update your progress regularly.",
            styles["SmallBody"],
        ),
    ])

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()


def _table_style(font_size=8):
    return TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#285F6B")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), font_size),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#C5DDE0")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white, colors.HexColor("#F3F8F8")
        ]),
        ("PADDING", (0, 0), (-1, -1), 5),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ])


def render(student_id, student):
    """Render the Placement Analytics & Reports page for one student."""
    records = db.history(student_id)
    skills = db.skills(student_id)
    companies = db.companies(student_id)
    resume = db.get_resume(student_id)

    readiness, level, total_minutes, average_score = _readiness(records)

    st.subheader("📈 Placement Analytics & Reports")
    st.write(
        "Review your preparation progress across activities, skills, "
        "target companies and resume development."
    )

    st.markdown("### 🎯 Overall Preparation")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Activities", len(records))
    c2.metric("Preparation Time", f"{total_minutes} min")
    c3.metric(
        "Average Score",
        f"{average_score:.1f}/100" if records else "—",
    )
    c4.metric("Readiness Score", f"{readiness}%")

    st.progress(readiness / 100, text=f"{level} — {readiness}% readiness")

    st.divider()
    st.markdown("### 💻 Skills Analytics")
    if skills:
        skill_df = pd.DataFrame(skills)
        avg_skill = float(skill_df["progress"].mean())
        total_skill_minutes = int(skill_df["practice_minutes"].sum())
        a, b, c = st.columns(3)
        a.metric("Skills Tracked", len(skill_df))
        b.metric("Average Skill Progress", f"{avg_skill:.1f}%")
        c.metric("Skill Practice Time", f"{total_skill_minutes} min")
        st.bar_chart(
            skill_df.set_index("skill_name")["progress"],
            color="#367D8A",
        )
        st.dataframe(
            skill_df[["skill_name", "proficiency", "progress", "practice_minutes"]],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No skill records yet. Add skills in the Skills Tracker tab.")

    st.divider()
    st.markdown("### 🏢 Company Analytics")
    if companies:
        company_df = pd.DataFrame(companies)
        a, b, c = st.columns(3)
        a.metric("Companies Tracked", len(company_df))
        a_count = int((company_df["application_status"] != "Interested").sum())
        b.metric("Applications in Progress", a_count)
        c.metric(
            "Selected",
            int((company_df["application_status"] == "Selected").sum()),
        )
        chart = company_df.set_index("company_name")[
            ["aptitude_progress", "coding_progress", "interview_progress"]
        ].copy()
        chart.columns = ["Aptitude", "Coding", "Interview"]
        st.bar_chart(chart.clip(0, 100), color=["#367D8A", "#285F6B", "#133336"])
        st.dataframe(
            company_df[[
                "company_name", "job_role", "application_status",
                "aptitude_progress", "coding_progress", "interview_progress",
            ]],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No companies added yet. Add companies in Company Preparation.")

    st.divider()
    st.markdown("### 📄 Resume Analytics")
    if resume:
        st.metric("Resume Completion", f"{int(resume['completion'])}%")
        st.progress(
            int(resume["completion"]) / 100,
            text=f"{int(resume['completion'])}% completed",
        )
        st.caption(f"Last updated: {resume['updated_at']}")
        if resume.get("improvements"):
            st.info("Areas to improve: " + resume["improvements"])
    else:
        st.info("No resume details saved yet. Use the Resume Tracker tab.")

    st.divider()
    st.markdown("### 📥 Download Your Placement Report")
    st.write(
        "Create a PDF containing your profile, preparation summary, "
        "activity history, skill progress, company preparation and resume details."
    )

    try:
        pdf_bytes = _make_pdf(student, records, skills, companies, resume)
        safe_usn = "".join(
            ch for ch in str(student.get("usn", "student"))
            if ch.isalnum() or ch in ("-", "_")
        )
        filename = f"Placement_Report_{safe_usn or 'student'}.pdf"
        st.download_button(
            label="📄 Download Placement Report (PDF)",
            data=pdf_bytes,
            file_name=filename,
            mime="application/pdf",
            use_container_width=True,
        )
    except Exception as exc:
        st.error(
            "Could not generate the PDF report. Check that ReportLab is installed. "
            f"Details: {exc}"
        )
