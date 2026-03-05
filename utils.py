from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from io import BytesIO

def calculate_exam_total(mid_sem, exam_score):
    """Calculate exam total (70%) from mid sem and exam scores"""
    return ((float(mid_sem) + float(exam_score)) / 200) * 70

def calculate_remarks(total_score):
    """Get remarks based on total score"""
    if total_score >= 80:
        return "EXCELLENT"
    elif total_score >= 70:
        return "VERY GOOD"
    elif total_score >= 60:
        return "GOOD"
    elif total_score >= 50:
        return "CREDIT"
    elif total_score >= 40:
        return "PASS"
    else:
        return "FAIL"

def get_remark_color(remarks):
    """Get color for remark background"""
    colors_map = {
        'EXCELLENT': colors.HexColor('#d4edda'),      # Light Green
        'VERY GOOD': colors.HexColor('#cce5ff'),      # Light Blue
        'GOOD': colors.HexColor('#fff3cd'),           # Light Yellow
        'CREDIT': colors.HexColor('#d1ecf1'),         # Light Cyan
        'PASS': colors.HexColor('#e2d1c6'),           # Light Brown
        'FAIL': colors.HexColor('#f8d7da')            # Light Red
    }
    return colors_map.get(remarks.upper(), colors.white)

def generate_pdf_report(student, subjects):
    """Generate PDF report matching the image exactly"""
    buffer = BytesIO()
    
    # Use landscape A4
    doc = SimpleDocTemplate(
        buffer, 
        pagesize=landscape(A4),
        topMargin=0.3*inch,
        bottomMargin=0.3*inch,
        leftMargin=0.4*inch,
        rightMargin=0.4*inch
    )
    
    elements = []
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=20,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#003366'),
        spaceAfter=2,
        fontName='Helvetica-Bold'
    )
    
    subtitle_style = ParagraphStyle(
        'CustomSubTitle',
        parent=styles['Heading2'],
        fontSize=16,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#666666'),
        spaceAfter=12,
        fontName='Helvetica-Bold'
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=9,
        leading=12
    )
    
    small_style = ParagraphStyle(
        'CustomSmall',
        parent=styles['Normal'],
        fontSize=7,
        leading=9,
        alignment=TA_CENTER
    )
    
    # School Header
    elements.append(Paragraph("LUCKY STAR ACADEMY", title_style))
    elements.append(Paragraph("STUDENT'S TERMINAL REPORT", subtitle_style))
    elements.append(Spacer(1, 0.1*inch))
    
    # Student Info - Two rows as in image
    info_data = [
        [f"Name: {student.name}", f"Gender: {student.gender}", f"Class: {student.student_class}"],
        [f"Term: {student.term}", f"Academic Year: {student.academic_year}", f"Vacation Date: {student.vacation_date}"],
        [f"Next Term: {student.next_term_date}", f"Average Score: {student.average_score}%", f"Overall Position: {student.overall_position}"]
    ]
    
    info_table = Table(info_data, colWidths=[3.2*inch, 2.8*inch, 3.2*inch])
    info_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 2),
        ('RIGHTPADDING', (0, 0), (-1, -1), 2),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
    ]))
    elements.append(info_table)
    elements.append(Spacer(1, 0.15*inch))
    
    # Subjects Table - Exactly as in image
    subject_data = [['SUBJECT', 'CLASS SCORE (30%)', 'EXAMS SCORE (70%)', 'TOTAL SCORE (100%)', 'POSITION', 'REMARKS']]
    
    for subject in subjects:
        subject_data.append([
            subject.name,
            f"{subject.class_score:.1f}",
            f"{subject.exam_total:.1f}",
            f"{subject.total_score:.1f}",
            subject.position,
            subject.remarks.upper()
        ])
    
    # Adjust column widths based on content
    subject_table = Table(subject_data, colWidths=[2.3*inch, 1.1*inch, 1.1*inch, 1.1*inch, 0.7*inch, 1.5*inch])
    
    # Build table style
    table_style = [
        # Header row
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#003366')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
        ('TOPPADDING', (0, 0), (-1, 0), 6),
        
        # Data rows
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('ALIGN', (1, 1), (4, -1), 'CENTER'),
        ('ALIGN', (5, 1), (5, -1), 'CENTER'),
        ('ALIGN', (0, 1), (0, -1), 'LEFT'),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 4),
        ('TOPPADDING', (0, 1), (-1, -1), 4),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]
    
    # Add background colors for remarks column
    for i, subject in enumerate(subjects, start=1):
        color = get_remark_color(subject.remarks)
        table_style.append(('BACKGROUND', (5, i), (5, i), color))
    
    subject_table.setStyle(TableStyle(table_style))
    elements.append(subject_table)
    elements.append(Spacer(1, 0.15*inch))
    
    # Attendance & Behavior
    attendance_data = [
        [f"ATTENDANCE: {student.attendance_present} DAYS OUT OF {student.attendance_total} DAYS"],
        [f"ATTITUDE: {student.attitude}"],
        [f"WEAKNESS THAT NEEDS IMPROVEMENT: {student.weakness}"]
    ]
    
    attendance_table = Table(attendance_data, colWidths=[9.5*inch])
    attendance_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
    ]))
    elements.append(attendance_table)
    elements.append(Spacer(1, 0.1*inch))
    
    # Teacher's Remarks
    teacher_data = [
        [f"CLASS TEACHER'S OVERALL REMARKS: {student.overall_remark}"],
        [f"CLASS TEACHER NAME: {student.teacher_name}     SIGNATURE: {student.signature}     CONTACT: {student.teacher_contact}"]
    ]
    
    teacher_table = Table(teacher_data, colWidths=[9.5*inch])
    teacher_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
    ]))
    elements.append(teacher_table)
    elements.append(Spacer(1, 0.1*inch))
    
    # Fees Section - Exactly as in image
    fees_data = [
        ['SCHOOL FEES/BILLS INFORMATION', 'AMOUNT(GHS)'],
        ['Current School Fees Owed', f"{student.current_fees:.2f}"],
        ['Next Term School Fees', f"{student.next_term_fees:.2f}"],
        ['Graduation/Awards levy', f"{student.graduation_levy:.2f}"],
        ['Total Fees', f"{student.total_fees:.2f}"],
        ['Feeding Fees', f"{student.feeding_fees:.2f}"],
        ['Islamic Studies Fees', f"{student.islamic_fees:.2f}"]
    ]
    
    fees_table = Table(fees_data, colWidths=[6.5*inch, 3.0*inch])
    fees_table.setStyle(TableStyle([
        # Header
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#003366')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        
        # Data rows
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('ALIGN', (1, 1), (1, -1), 'RIGHT'),
        ('ALIGN', (0, 1), (0, -1), 'LEFT'),
        
        # Total row highlight
        ('BACKGROUND', (0, 4), (-1, 4), colors.lightgrey),
        ('FONTNAME', (0, 4), (-1, 4), 'Helvetica-Bold'),
        
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
    ]))
    elements.append(fees_table)
    elements.append(Spacer(1, 0.1*inch))
    
    # Bank Details - Match the image
    bank_text = "Please Pay fees at the School Administration, or at bank: Baobab Microfinance Co.Ltd., Yendi Branch<br/>"
    bank_text += "Bank Account No: 161-050-102-53-76<br/>"
    bank_text += "Signed: Mr. Abdul-Rauf Yakubu Tel: 024-443-2813 Cont: 024-443-2813"
    
    bank_info = Paragraph(bank_text, normal_style)
    elements.append(bank_info)
    elements.append(Spacer(1, 0.05*inch))
    
    # Address
    address_text = "Locate our Campuses at Nayifilong behind Adalachi Biznes World and Kpatuya Adjacent Kpatuya Zaachi Palace, "
    address_text += "near Dagbon State Snr. High Tech. Sch. P.O. Box YD 154, Yendi, Northern Region, Ghana, W/Africa. "
    address_text += "Tel: 024-042-3100 /024-048-5954 /0547646286"
    
    address = Paragraph(address_text, small_style)
    elements.append(address)
    
    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    return buffer