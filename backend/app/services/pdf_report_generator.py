
from io import BytesIO
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle
)
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    KeepTogether
)
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics


def generate_interview_pdf(report_data):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=45,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="ReportTitle",
        parent=styles["Title"],
        fontSize=22,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#17365D"),
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        name="SectionHeading",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=colors.HexColor("#17365D"),
        spaceBefore=14,
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        name="QuestionHeading",
        parent=styles["Heading3"],
        fontSize=11,
        textColor=colors.HexColor("#0077B6"),
        spaceBefore=10,
        spaceAfter=6
    ))

    styles.add(ParagraphStyle(
        name="BodyCustom",
        parent=styles["BodyText"],
        fontSize=9,
        leading=14,
        alignment=TA_LEFT
    ))

    story = []

    def safe_text(value):
        if value is None:
            return "Not available"

        return (
            str(value)
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace("\n", "<br/>")
        )

    # ==================================================
    # TITLE
    # ==================================================

    story.append(Paragraph(
        "AI MOCK INTERVIEW REPORT",
        styles["ReportTitle"]
    ))

    story.append(Paragraph(
        "AI-Powered Interview Performance Analysis",
        styles["BodyCustom"]
    ))

    story.append(Spacer(1, 20))

    # ==================================================
    # CANDIDATE INFORMATION
    # ==================================================

    story.append(Paragraph(
        "1. Candidate Information",
        styles["SectionHeading"]
    ))

    candidate_data = [
        ["Candidate Name", safe_text(report_data.get("candidate_name"))],
        ["Session ID", safe_text(report_data.get("session_id"))],
        ["Target Role", safe_text(report_data.get("target_role"))],
        ["Interview Topic", safe_text(report_data.get("topic"))],
        ["Difficulty", safe_text(report_data.get("difficulty"))],
        ["Interview Mode", safe_text(report_data.get("mode"))],
        ["Status", safe_text(report_data.get("status"))],
        ["Created At", safe_text(report_data.get("created_at"))],
        ["Completed At", safe_text(report_data.get("completed_at"))]
    ]

    candidate_table = Table(
        candidate_data,
        colWidths=[140, 350]
    )

    candidate_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EAF2F8")),
        ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#17365D")),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D5DDE5")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7)
    ]))

    story.append(candidate_table)

    # ==================================================
    # PERFORMANCE SUMMARY
    # ==================================================

    story.append(Paragraph(
        "2. Interview Performance Summary",
        styles["SectionHeading"]
    ))

    total_score = report_data.get("total_score") or 0
    maximum_score = report_data.get("maximum_score") or 10

    performance_data = [
        ["Total Questions", str(report_data.get("total_questions", 0))],
        ["Answered Questions", str(report_data.get("answered_questions", 0))],
        ["Overall Score", f"{total_score}/{maximum_score}"]
    ]

    performance_table = Table(
        performance_data,
        colWidths=[200, 290]
    )

    performance_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F4F7FA")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D5DDE5")),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
    ]))

    story.append(performance_table)

    # ==================================================
    # QUESTION-WISE EVALUATION
    # ==================================================

    story.append(Paragraph(
        "3. Question-wise Evaluation",
        styles["SectionHeading"]
    ))

    questions = report_data.get("questions", [])

    for question in questions:

        question_number = question.get("question_number", 0)
        question_text = safe_text(question.get("question_text"))
        ideal_answer = safe_text(question.get("ideal_answer"))
        candidate_answer = safe_text(question.get("candidate_answer"))

        score = question.get("score")
        if score is None:
            score = 0

        evaluation = question.get("evaluation") or {}

        question_content = []

        question_content.append(Paragraph(
            f"Question {question_number}: {question_text}",
            styles["QuestionHeading"]
        ))

        question_content.append(Paragraph(
            f"<b>Ideal Answer:</b><br/>{ideal_answer}",
            styles["BodyCustom"]
        ))

        question_content.append(Spacer(1, 6))

        question_content.append(Paragraph(
            f"<b>Candidate Answer:</b><br/>{candidate_answer}",
            styles["BodyCustom"]
        ))

        question_content.append(Spacer(1, 6))

        question_content.append(Paragraph(
            f"<b>Score:</b> {score}/10",
            styles["BodyCustom"]
        ))

        question_content.append(Spacer(1, 6))

        question_content.append(Paragraph(
            f"<b>Feedback:</b> {safe_text(evaluation.get('feedback'))}",
            styles["BodyCustom"]
        ))

        strengths = evaluation.get("strengths", [])
        if strengths:
            question_content.append(Paragraph(
                "<b>Strengths:</b>",
                styles["BodyCustom"]
            ))

            for strength in strengths:
                question_content.append(Paragraph(
                    f"- {safe_text(strength)}",
                    styles["BodyCustom"]
                ))

        suggestions = evaluation.get("suggestions", [])
        if suggestions:
            question_content.append(Paragraph(
                "<b>Improvement Suggestions:</b>",
                styles["BodyCustom"]
            ))

            for suggestion in suggestions:
                question_content.append(Paragraph(
                    f"- {safe_text(suggestion)}",
                    styles["BodyCustom"]
                ))

        question_table = Table(
            [[question_content]],
            colWidths=[490]
        )

        question_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
            ("BOX", (0, 0), (-1, -1), 0.7, colors.HexColor("#D5DDE5")),
            ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ("VALIGN", (0, 0), (-1, -1), "TOP")
        ]))

        story.append(KeepTogether(question_table))
        story.append(Spacer(1, 12))

    # ==================================================
    # FOOTER
    # ==================================================

    def add_footer(canvas, doc):

        canvas.saveState()

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)

        canvas.drawString(
            40,
            25,
            "AI Mock Interview Coach | Generated Report"
        )

        canvas.drawRightString(
            A4[0] - 40,
            25,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    # ==================================================
    # GENERATE PDF
    # ==================================================

    document.build(
        story,
        onFirstPage=add_footer,
        onLaterPages=add_footer
    )

    buffer.seek(0)

    return buffer
