from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

def generate_report(crop, fertilizer, score, status):

    pdf = SimpleDocTemplate("Soil_Report.pdf")

    styles = getSampleStyleSheet()

    story = []

    story.append(Paragraph("<b>Soil Health Detection Report</b>", styles["Title"]))

    story.append(Paragraph(f"<b>Recommended Crop:</b> {crop}", styles["BodyText"]))

    story.append(Paragraph(f"<b>Fertilizer:</b> {fertilizer}", styles["BodyText"]))

    story.append(Paragraph(f"<b>Soil Health Score:</b> {score}/100", styles["BodyText"]))

    story.append(Paragraph(f"<b>Status:</b> {status}", styles["BodyText"]))

    pdf.build(story)