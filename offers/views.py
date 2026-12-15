
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib.staticfiles import finders
from datetime import date
from decimal import Decimal
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer,
    Table, TableStyle, HRFlowable, KeepTogether
)
from reportlab.lib.utils import ImageReader

from .models import offer


COMPANY_NAME = "ARAH INFOTECH PVT LTD"
TAGLINE = "Driven by Passion, Powered by Technology"


def home(request):
    return render(request, 'offers/home.html')


def create_offer(request):
    if request.method == 'POST':
        offer.objects.create(
            candidate_name=request.POST.get('candidate_name'),
            candidate_email=request.POST.get('candidate_email'),
            job_title=request.POST.get('job_title'),
            company_name=request.POST.get('company_name'),
            salary=request.POST.get('salary'),
            joining_date=request.POST.get('joining_date')
        )
        return redirect('candidate_list')

    return render(request, 'offers/create_offer.html')


def candidate_list(request):
    candidates = offer.objects.all()
    return render(request, 'offers/candidate_list.html', {
        'candidates': candidates
    })


def offer_preview(request, candidate_id):
    candidate = get_object_or_404(offer, id=candidate_id)

    monthly_salary = Decimal(str(candidate.salary))
    annual_ctc = monthly_salary * 12

    return render(request, 'offers/offer_preview.html', {
        'candidate': candidate,
        'monthly_salary': monthly_salary,
        'annual_ctc': annual_ctc,
    })


def number_to_words_indian(number):
    ones = [
        "", "One", "Two", "Three", "Four", "Five",
        "Six", "Seven", "Eight", "Nine", "Ten",
        "Eleven", "Twelve", "Thirteen", "Fourteen",
        "Fifteen", "Sixteen", "Seventeen", "Eighteen",
        "Nineteen"
    ]

    tens = [
        "", "", "Twenty", "Thirty", "Forty", "Fifty",
        "Sixty", "Seventy", "Eighty", "Ninety"
    ]

    def below_thousand(n):
        if n < 20:
            return ones[n]
        if n < 100:
            return tens[n // 10] + (
                " " + ones[n % 10] if n % 10 else ""
            )
        return ones[n // 100] + " Hundred" + (
            " " + below_thousand(n % 100) if n % 100 else ""
        )

    if number == 0:
        return "Zero"

    parts = []

    for value, name in [
        (10000000, "Crore"),
        (100000, "Lakh"),
        (1000, "Thousand"),
        (1, "")
    ]:
        if number >= value:
            count = number // value
            number %= value
            parts.append(
                below_thousand(count) +
                (" " + name if name else "")
            )

    return " ".join(parts)


def draw_page(canvas_obj, doc):
    canvas_obj.saveState()

    width, height = A4

    # Navy blue company header
    canvas_obj.setFillColor(colors.HexColor("#12345A"))
    canvas_obj.rect(
        0, height - 42 * mm,
        width, 42 * mm,
        fill=1, stroke=0
    )

    # Load the uploaded company logo
    logo_path = finders.find('offers/images/arah_logo.png')

    if logo_path:
        try:
            logo = ImageReader(logo_path)
            canvas_obj.drawImage(
                logo,
                17 * mm,
                height - 34 * mm,
                width=25 * mm,
                height=25 * mm,
                preserveAspectRatio=True,
                anchor='c',
                mask='auto'
            )
        except Exception:
            pass

    # Company name and tagline
    canvas_obj.setFillColor(colors.white)
    canvas_obj.setFont("Helvetica-Bold", 15)
    canvas_obj.drawString(
        48 * mm, height - 19 * mm, COMPANY_NAME
    )

    canvas_obj.setFont("Helvetica", 9)
    canvas_obj.drawString(
        48 * mm, height - 26 * mm, TAGLINE
    )

    # Footer
    canvas_obj.setStrokeColor(colors.HexColor("#D5DFEA"))
    canvas_obj.line(
        18 * mm, 17 * mm,
        width - 18 * mm, 17 * mm
    )

    canvas_obj.setFillColor(colors.HexColor("#64748B"))
    canvas_obj.setFont("Helvetica", 8)
    canvas_obj.drawString(
        18 * mm, 11 * mm, COMPANY_NAME
    )

    canvas_obj.drawRightString(
        width - 18 * mm, 11 * mm,
        f"Page {doc.page}"
    )

    canvas_obj.restoreState()


def download_offer_pdf(request, candidate_id):
    candidate = get_object_or_404(offer, id=candidate_id)

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=50 * mm,
        bottomMargin=25 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "OfferTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=21,
        leading=26,
        alignment=1,
        textColor=colors.HexColor("#12345A"),
        spaceAfter=5 * mm
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=15,
        textColor=colors.HexColor("#12345A"),
        spaceBefore=5 * mm,
        spaceAfter=3 * mm
    )

    body_style = ParagraphStyle(
        "OfferBody",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=15,
        textColor=colors.HexColor("#263445"),
        spaceAfter=3 * mm
    )

    small_style = ParagraphStyle(
        "SmallText",
        parent=body_style,
        fontSize=8.5,
        leading=12
    )

    story = []

    story.append(Paragraph("EMPLOYMENT OFFER LETTER", title_style))

    story.append(HRFlowable(
        width="100%",
        thickness=1.5,
        color=colors.HexColor("#2C65A0"),
        spaceAfter=5 * mm
    ))

    story.append(Paragraph(
        f"<b>Offer Date:</b> {date.today().strftime('%d %B %Y')}",
        body_style
    ))

    story.append(Paragraph(
        f"Dear <b>{escape(candidate.candidate_name)}</b>,",
        body_style
    ))

    story.append(Paragraph(
        "We are pleased to extend this employment offer to you "
        "at Arah Infotech Pvt Ltd. We look forward to welcoming "
        "you to our team.",
        body_style
    ))

    story.append(Paragraph("CANDIDATE DETAILS", heading_style))

    candidate_data = [
        ["Candidate Name", escape(candidate.candidate_name)],
        ["Email Address", escape(candidate.candidate_email)],
        ["Designation", escape(candidate.job_title)],
        ["Company", COMPANY_NAME],
        ["Joining Date", candidate.joining_date.strftime("%d %B %Y")],
    ]

    details_table = Table(
        candidate_data,
        colWidths=[48 * mm, 112 * mm]
    )

    details_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1),
         colors.HexColor("#EAF1F8")),
        ("TEXTCOLOR", (0, 0), (0, -1),
         colors.HexColor("#12345A")),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.5,
         colors.HexColor("#D5DFEA")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))

    story.append(details_table)

    # Existing database salary is treated as monthly salary
    monthly_salary = Decimal(str(candidate.salary))
    annual_ctc = monthly_salary * 12

    salary_words = number_to_words_indian(int(annual_ctc))

    story.append(Paragraph("COMPENSATION DETAILS", heading_style))

    salary_data = [
        ["Salary Description", "Amount"],
        ["Monthly Salary", f"Rs. {monthly_salary:,.2f}"],
        ["Annual CTC", f"Rs. {annual_ctc:,.2f}"],
    ]

    salary_table = Table(
        salary_data,
        colWidths=[105 * mm, 55 * mm]
    )

    salary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#12345A")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTNAME", (0, 2), (-1, 2), "Helvetica-Bold"),
        ("BACKGROUND", (0, 2), (-1, 2),
         colors.HexColor("#EAF1F8")),
        ("GRID", (0, 0), (-1, -1), 0.5,
         colors.HexColor("#D5DFEA")),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))

    story.append(salary_table)
    story.append(Spacer(1, 3 * mm))

    story.append(Paragraph(
        f"<b>Annual CTC in words:</b> "
        f"{salary_words} Rupees Only.",
        body_style
    ))

    story.append(Paragraph(
        "Annual CTC is calculated as monthly salary multiplied "
        "by 12. The final compensation structure, benefits and "
        "deductions are subject to HR confirmation.",
        small_style
    ))

    story.append(Paragraph("EMPLOYMENT TERMS", heading_style))

    terms = [
        "1. Employment terms and conditions: To be confirmed by HR.",
        "2. Probation period: To be specified by HR.",
        "3. Notice period: To be specified by HR.",
        "4. Work location and working arrangements: To be confirmed by HR.",
    ]

    for term in terms:
        story.append(Paragraph(term, body_style))

    story.append(Paragraph(
        "Please review the offer details and confirm your acceptance "
        "after the company-approved terms have been finalised.",
        body_style
    ))

    signature_data = [[
        Paragraph(
            "<b>For Arah Infotech Pvt Ltd</b><br/><br/><br/>"
            "________________________<br/>"
            "Authorised HR Signature<br/>"
            "Name: __________________",
            small_style
        ),
        Paragraph(
            "<b>Candidate Acceptance</b><br/><br/><br/>"
            "________________________<br/>"
            "Candidate Signature<br/>"
            "Date: __________________",
            small_style
        )
    ]]

    signature_table = Table(
        signature_data,
        colWidths=[80 * mm, 80 * mm]
    )

    signature_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BOX", (0, 0), (-1, -1), 0.6,
         colors.HexColor("#D5DFEA")),
        ("INNERGRID", (0, 0), (-1, -1), 0.5,
         colors.HexColor("#D5DFEA")),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))

    story.append(Spacer(1, 8 * mm))
    story.append(KeepTogether([signature_table]))

    doc.build(
        story,
        onFirstPage=draw_page,
        onLaterPages=draw_page
    )

    buffer.seek(0)

    response = HttpResponse(
        buffer.getvalue(),
        content_type="application/pdf"
    )

    response["Content-Disposition"] = (
        'attachment; filename="arah_infotech_offer_letter.pdf"'
    )

    return response
