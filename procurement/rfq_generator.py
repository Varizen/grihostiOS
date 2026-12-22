"""
RFQ PDF Generator with Unique QR Watermarks
Generates per-page QR codes to prevent bid collusion/syndication
"""

import os
import json
import uuid
import hashlib
from datetime import datetime, timedelta
from pathlib import Path
import qrcode
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image as RLImage
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
import PyPDF2
from io import BytesIO
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

class RFQGenerator:
    """Generate secure, unique RFQ PDFs with QR watermarks"""
    
    def __init__(self, base_dir="/tmp/rfq_packages"):
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.submissions_log = self.base_dir / "submissions.json"
        self.load_submissions()
    
    def load_submissions(self):
        """Load existing submissions log"""
        if self.submissions_log.exists():
            with open(self.submissions_log) as f:
                self.submissions = json.load(f)
        else:
            self.submissions = []
    
    def save_submission(self, firm_data):
        """Save submission record"""
        self.submissions.append(firm_data)
        with open(self.submissions_log, 'w') as f:
            json.dump(self.submissions, f, indent=2, default=str)
    
    def generate_firm_id(self, company_name, email):
        """Generate unique, secure firm ID"""
        hash_input = f"{company_name}:{email}:{datetime.now().isoformat()}"
        firm_hash = hashlib.sha256(hash_input.encode()).hexdigest()[:12].upper()
        firm_id = f"FIRM-{firm_hash}"
        return firm_id
    
    def generate_page_qr(self, firm_id, page_num, total_pages):
        """Generate QR code for a specific page"""
        qr_data = f"FIRM:{firm_id}|PAGE:{page_num}|TOTAL:{total_pages}|ISSUED:{datetime.now().isoformat()}"
        
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=4,
            border=1,
        )
        qr.add_data(qr_data)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        return img
    
    def create_watermarked_pdf(self, firm_id, company_name, email):
        """Create the complete RFQ PDF with per-page QR watermarks"""
        
        output_dir = self.base_dir / firm_id
        output_dir.mkdir(exist_ok=True)
        
        pdf_path = output_dir / f"RFQ_173_Ullon_STFL_{firm_id}.pdf"
        
        # Create PDF with ReportLab
        doc = SimpleDocTemplate(str(pdf_path), pagesize=A4,
                               topMargin=0.5*inch, bottomMargin=0.5*inch,
                               leftMargin=0.75*inch, rightMargin=0.75*inch)
        
        styles = getSampleStyleSheet()
        story = []
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=28,
            textColor=colors.HexColor('#1f2937'),
            spaceAfter=6,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#1f2937'),
            spaceAfter=10,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        )
        
        body_style = ParagraphStyle(
            'CustomBody',
            parent=styles['Normal'],
            fontSize=11,
            textColor=colors.HexColor('#4b5563'),
            spaceAfter=10,
            alignment=TA_JUSTIFY,
            leading=14
        )
        
        # Title
        story.append(Paragraph("REQUEST FOR QUOTATION", title_style))
        story.append(Paragraph("173 Ullon STFL 33×12 / 36×12 Two-Storey 828 sqft Turnkey Construction", 
                              ParagraphStyle('Subtitle', parent=styles['Normal'], fontSize=12, 
                                            textColor=colors.HexColor('#6b7280'), alignment=TA_CENTER)))
        story.append(Spacer(1, 0.3*inch))
        
        # Firm Info (non-disclosure)
        story.append(Paragraph("CONFIDENTIAL SUBMISSION", heading_style))
        info_data = [
            ['Issued To:', company_name],
            ['Submission Date:', datetime.now().strftime('%B %d, %Y')],
            ['Deadline:', (datetime.now() + timedelta(days=8)).strftime('%B %d, %Y')],
            ['Document ID:', firm_id]
        ]
        info_table = Table(info_data, colWidths=[1.5*inch, 4*inch])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f3f4f6')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#374151')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e5e7eb'))
        ]))
        story.append(info_table)
        story.append(Spacer(1, 0.2*inch))
        
        # Anti-Collusion Warning
        warning_text = """
        <b>⚠️ ANTI-COLLUSION NOTICE:</b> This document is uniquely watermarked with your firm's identifier on every page. 
        Sharing this document with competitors, bid-rigging, or collusion will result in immediate disqualification and referral 
        to relevant authorities. Each page contains a QR code tracking unauthorized distribution.
        """
        story.append(Paragraph(warning_text, body_style))
        story.append(Spacer(1, 0.2*inch))
        
        # PROJECT OVERVIEW
        story.append(Paragraph("1. PROJECT OVERVIEW", heading_style))
        project_text = """
        <b>Location:</b> 173 Ullon, Dhanmondi, Dhaka<br/>
        <b>Type:</b> Residential Two-Storey Building<br/>
        <b>Footprint:</b> 33×12 ft (Primary) / 36×12 ft (Rear Section)<br/>
        <b>Total Buildable Area:</b> 828 sqft<br/>
        <b>Delivery Model:</b> Complete Turnkey Construction<br/>
        """
        story.append(Paragraph(project_text, body_style))
        story.append(Spacer(1, 0.1*inch))
        
        # PROJECT SCOPE
        story.append(Paragraph("2. PROJECT SCOPE", heading_style))
        scope_text = """
        This is a complete turnkey residential project requiring single contractor responsibility from foundation to 
        occupancy-ready finish. Scope includes:<br/><br/>
        <b>→ Structural Work:</b> RCC frame, walls, floors, roof with modern waterproofing and load-bearing design<br/>
        <b>→ Architectural Design:</b> Two-storey optimized layout, space planning, material scheduling<br/>
        <b>→ Electrical Installation:</b> Full internal wiring, distribution board, lighting, power outlets, circuit protection<br/>
        <b>→ Plumbing & Sanitation:</b> Water supply, drainage, sanitary fixtures, water storage integration<br/>
        <b>→ Finishing & Detailing:</b> Paint, flooring, door/window frames, final detailing and cleanup<br/>
        <b>→ Quality Assurance:</b> Testing, inspection protocols, compliance certification<br/>
        """
        story.append(Paragraph(scope_text, body_style))
        story.append(Spacer(1, 0.1*inch))
        
        # SUBMISSION REQUIREMENTS
        story.append(Paragraph("3. SUBMISSION REQUIREMENTS", heading_style))
        
        story.append(Paragraph("<b>Design Submission:</b>", ParagraphStyle('SubHeading', parent=styles['Normal'], 
                                                                          fontSize=11, fontName='Helvetica-Bold')))
        design_text = """
        → Architectural drawings (floor plans, elevations, sections) with material specifications<br/>
        → Structural design calculations and load analysis<br/>
        → MEP (Mechanical, Electrical, Plumbing) design documentation<br/>
        → Sustainability and energy efficiency analysis<br/>
        """
        story.append(Paragraph(design_text, body_style))
        
        story.append(Paragraph("<b>Technical Quotation:</b>", ParagraphStyle('SubHeading', parent=styles['Normal'], 
                                                                           fontSize=11, fontName='Helvetica-Bold')))
        quotation_text = """
        → Item-wise material costs and quantities (use provided Excel template)<br/>
        → Labour costs broken down by trade and duration<br/>
        → Construction timeline with milestone schedule<br/>
        → Quality assurance and testing protocols<br/>
        → Total project cost with payment milestone breakdown (25% mobilization, 50% at 50% completion, 25% at handover)<br/>
        """
        story.append(Paragraph(quotation_text, body_style))
        story.append(Spacer(1, 0.2*inch))
        
        # EVALUATION CRITERIA
        story.append(Paragraph("4. EVALUATION CRITERIA", heading_style))
        criteria_data = [
            ['Criterion', 'Weight', 'Description'],
            ['Design Quality', '25%', 'Architectural feasibility, innovation, sustainability'],
            ['Cost Competitiveness', '30%', 'Total project cost relative to market and quality'],
            ['Timeline Realism', '15%', 'Achievable construction schedule with contingencies'],
            ['Experience & References', '20%', 'Contractor track record, completed projects, client feedback'],
            ['Quality & Compliance', '10%', 'QA protocols, testing, regulatory compliance capability'],
        ]
        criteria_table = Table(criteria_data, colWidths=[1.8*inch, 0.8*inch, 2.4*inch])
        criteria_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f2937')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#d1d5db')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9fafb')])
        ]))
        story.append(criteria_table)
        story.append(Spacer(1, 0.2*inch))
        
        # SUBMISSION DETAILS
        story.append(Paragraph("5. SUBMISSION DETAILS", heading_style))
        submission_text = """
        <b>Deadline:</b> December 27, 2026 at 17:00 Bangladesh Standard Time (BST)<br/>
        <b>Submission Format:</b> Email to rfq@grihosti.xyz with subject line: "RFQ - 173 Ullon STFL - [Your Company Name]"<br/>
        <b>Attachments:</b> Design drawings (PDF), Technical quotation (Excel template), Company credentials, References<br/>
        <b>Late Submissions:</b> Will not be accepted. Email timestamp is proof of submission time.<br/>
        """
        story.append(Paragraph(submission_text, body_style))
        story.append(Spacer(1, 0.2*inch))
        
        # PRE-BID MEETING
        story.append(Paragraph("6. PRE-BID MEETING", heading_style))
        prebid_text = """
        A pre-bid meeting will be held on <b>December 23, 2026 at 15:00 BST</b> via Zoom video conference. 
        Attendance is optional but recommended to clarify technical details and ask questions.<br/><br/>
        <b>Meeting Link & Registration:</b> Details will be sent via email to all registered participants.<br/>
        <b>Recording:</b> Meeting will be recorded and shared with all participants for reference.
        """
        story.append(Paragraph(prebid_text, body_style))
        story.append(Spacer(1, 0.2*inch))
        
        # CONTACT INFO
        story.append(Paragraph("7. CONTACT & SUPPORT", heading_style))
        contact_text = """
        <b>RFQ Coordinator:</b> rfq@grihosti.xyz<br/>
        <b>Technical Queries:</b> technical@grihosti.xyz<br/>
        <b>Office Hours:</b> Monday–Friday, 09:00–17:00 BST<br/>
        <b>Phone:</b> +880-2-[CONTACT NUMBER]<br/>
        """
        story.append(Paragraph(contact_text, body_style))
        story.append(Spacer(1, 0.3*inch))
        
        # FOOTER WITH DOCUMENT ID
        footer_text = f"This document is unique to {company_name} (ID: {firm_id}). Distribution or sharing constitutes breach of confidentiality."
        story.append(Paragraph(footer_text, ParagraphStyle('Footer', parent=styles['Normal'], 
                                                          fontSize=9, textColor=colors.HexColor('#9ca3af'), 
                                                          alignment=TA_CENTER)))
        
        # Build PDF
        doc.build(story)
        
        # NOW add QR watermarks to each page
        self.add_qr_watermarks(str(pdf_path), firm_id)
        
        return str(pdf_path)
    
    def add_qr_watermarks(self, pdf_path, firm_id):
        """Add unique QR watermark to each page"""
        
        # Read PDF
        with open(pdf_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            writer = PyPDF2.PdfWriter()
            
            total_pages = len(reader.pages)
            
            for page_num in range(total_pages):
                page = reader.pages[page_num]
                
                # Generate QR for this page
                qr_img = self.generate_page_qr(firm_id, page_num + 1, total_pages)
                
                # Convert QR to PDF overlay
                qr_pdf = self.qr_to_pdf(qr_img, firm_id, page_num + 1, total_pages)
                qr_reader = PyPDF2.PdfReader(qr_pdf)
                qr_page = qr_reader.pages[0]
                
                # Overlay QR on bottom-right corner
                page.merge_page(qr_page)
                writer.add_page(page)
            
            # Write watermarked PDF
            with open(pdf_path, 'wb') as output:
                writer.write(output)
    
    def qr_to_pdf(self, qr_img, firm_id, page_num, total_pages):
        """Convert QR image to PDF page"""
        
        pdf_buffer = BytesIO()
        doc = SimpleDocTemplate(pdf_buffer, pagesize=A4, 
                               topMargin=0, bottomMargin=0, 
                               leftMargin=0, rightMargin=0)
        
        # Place QR in bottom-right corner
        qr_resized = qr_img.resize((0.6*inch, 0.6*inch), Image.Resampling.LANCZOS)
        qr_buffer = BytesIO()
        qr_resized.save(qr_buffer, format='PNG')
        qr_buffer.seek(0)
        
        # Create transparent background with QR
        story = []
        story.append(Spacer(1, 7.5*inch))  # Push to bottom
        
        # QR with label
        qr_data = f"P{page_num}/{total_pages}\n{firm_id}"
        qr_table = Table([[RLImage(qr_buffer, 0.6*inch, 0.6*inch)]], 
                        colWidths=[7.5*inch])
        qr_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
            ('RIGHTPADDING', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ]))
        story.append(qr_table)
        
        doc.build(story)
        pdf_buffer.seek(0)
        return pdf_buffer
    
    def create_firm_record(self, company, contact, email, phone, role):
        """Create and save firm submission record"""
        
        firm_id = self.generate_firm_id(company, email)
        
        firm_data = {
            'firmId': firm_id,
            'company': company,
            'contact': contact,
            'email': email,
            'phone': phone,
            'role': role,
            'submittedAt': datetime.now().isoformat(),
            'downloadedAt': None,
            'submissionAt': None,
            'status': 'generated'
        }
        
        self.save_submission(firm_data)
        
        return firm_data
    
    def generate_rfq_for_firm(self, company, contact, email, phone, role):
        """Main entry point: create everything for a firm"""
        
        # Create firm record
        firm_data = self.create_firm_record(company, contact, email, phone, role)
        firm_id = firm_data['firmId']
        
        # Generate PDF with QR watermarks
        pdf_path = self.create_watermarked_pdf(firm_id, company, email)
        
        # Create download token
        download_token = hashlib.sha256(f"{firm_id}:{datetime.now().isoformat()}".encode()).hexdigest()
        
        return {
            'firmId': firm_id,
            'email': email,
            'pdfPath': pdf_path,
            'downloadToken': download_token,
            'expiresAt': (datetime.now() + timedelta(hours=24)).isoformat()
        }


if __name__ == '__main__':
    # Test the generator
    generator = RFQGenerator()
    
    result = generator.generate_rfq_for_firm(
        company='ABC Construction Ltd',
        contact='Md. Rahman Khan',
        email='rahman@abcconstruction.bd',
        phone='+8801712345678',
        role='director'
    )
    
    print(f"✅ RFQ Generated")
    print(f"   Firm ID: {result['firmId']}")
    print(f"   PDF Path: {result['pdfPath']}")
    print(f"   Download Token: {result['downloadToken'][:16]}...")
    print(f"   Expires: {result['expiresAt']}")
