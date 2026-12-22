"""
RFQ Backend Server
Handles email gate, RFQ generation, secure downloads with per-page QR tracking
"""

from flask import Flask, request, jsonify, send_file, render_template_string
from flask_cors import CORS
import os
import json
import hashlib
from datetime import datetime, timedelta
from pathlib import Path
from rfq_generator import RFQGenerator
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email.mime.text import MIMEText
from email import encoders
import logging

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_DIR = Path("./rfq_packages")
UPLOAD_DIR.mkdir(exist_ok=True)

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize generator
rfq_generator = RFQGenerator(str(UPLOAD_DIR))

# Download tokens for security
download_tokens = {}


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'timestamp': datetime.now().isoformat()})


@app.route('/api/rfq/generate', methods=['POST'])
def generate_rfq():
    """
    Generate unique RFQ package for a firm
    Returns firm ID and schedules email with download link
    """
    
    try:
        data = request.json
        
        # Validate input
        required = ['company', 'contact', 'email', 'phone', 'role']
        if not all(k in data for k in required):
            return jsonify({'error': 'Missing required fields'}), 400
        
        company = data['company'].strip()
        contact = data['contact'].strip()
        email = data['email'].strip().lower()
        phone = data['phone'].strip()
        role = data['role'].strip()
        
        # Validate email
        if not email or '@' not in email:
            return jsonify({'error': 'Invalid email'}), 400
        
        # Check for duplicate submissions from same email (allow within 1 hour)
        for submission in rfq_generator.submissions:
            if submission['email'] == email:
                submitted_at = datetime.fromisoformat(submission['submittedAt'])
                if (datetime.now() - submitted_at).total_seconds() < 3600:
                    return jsonify({
                        'error': 'You have already requested an RFQ within the last hour. Check your email.',
                        'existingFirmId': submission['firmId']
                    }), 429
        
        # Generate RFQ
        logger.info(f"Generating RFQ for {company} ({email})")
        result = rfq_generator.generate_rfq_for_firm(company, contact, email, phone, role)
        
        # Create download token
        token = hashlib.sha256(f"{result['firmId']}:{result['downloadToken']}".encode()).hexdigest()
        download_tokens[token] = {
            'firmId': result['firmId'],
            'email': email,
            'pdfPath': result['pdfPath'],
            'expiresAt': datetime.now() + timedelta(hours=24),
            'createdAt': datetime.now()
        }
        
        # Send email with download link
        download_link = f"https://[YOUR-DOMAIN]/api/rfq/download?token={token}"
        send_rfq_email(email, company, contact, result['firmId'], download_link)
        
        logger.info(f"RFQ sent to {email} (Firm ID: {result['firmId']})")
        
        return jsonify({
            'success': True,
            'firmId': result['firmId'],
            'email': email,
            'message': 'RFQ package has been generated. Check your email for download link.'
        }), 200
    
    except Exception as e:
        logger.error(f"Error generating RFQ: {str(e)}")
        return jsonify({'error': 'Failed to generate RFQ'}), 500


@app.route('/api/rfq/download', methods=['GET'])
def download_rfq():
    """
    Download RFQ PDF with unique QR watermarks
    Token-based access with expiration
    """
    
    try:
        token = request.args.get('token')
        
        if not token or token not in download_tokens:
            return jsonify({'error': 'Invalid or expired download link'}), 401
        
        token_data = download_tokens[token]
        
        # Check expiration
        if datetime.now() > token_data['expiresAt']:
            del download_tokens[token]
            return jsonify({'error': 'Download link has expired'}), 401
        
        pdf_path = token_data['pdfPath']
        firm_id = token_data['firmId']
        
        if not os.path.exists(pdf_path):
            return jsonify({'error': 'File not found'}), 404
        
        # Log download
        logger.info(f"Download: {firm_id} from {token_data['email']}")
        
        # Update submission record
        for sub in rfq_generator.submissions:
            if sub['firmId'] == firm_id:
                sub['downloadedAt'] = datetime.now().isoformat()
                break
        rfq_generator.save_submission(rfq_generator.submissions)
        
        # Invalidate token after first use
        del download_tokens[token]
        
        return send_file(
            pdf_path,
            as_attachment=True,
            download_name=f"RFQ_173_Ullon_{firm_id}.pdf",
            mimetype='application/pdf'
        )
    
    except Exception as e:
        logger.error(f"Error downloading RFQ: {str(e)}")
        return jsonify({'error': 'Download failed'}), 500


@app.route('/api/rfq/verify', methods=['POST'])
def verify_qr():
    """
    Verify a document's QR code
    Used to detect unauthorized distribution/collusion
    """
    
    try:
        data = request.json
        firm_id = data.get('firmId')
        page_num = data.get('pageNumber')
        
        if not firm_id or not page_num:
            return jsonify({'error': 'Missing parameters'}), 400
        
        # Check if this firm is registered
        firm_found = False
        for sub in rfq_generator.submissions:
            if sub['firmId'] == firm_id:
                firm_found = True
                break
        
        if not firm_found:
            return jsonify({
                'status': 'suspicious',
                'message': 'Unknown firm ID detected',
                'action': 'Report flagged'
            }), 200
        
        # Log verification attempt
        logger.warning(f"QR verification: {firm_id} page {page_num}")
        
        return jsonify({
            'status': 'valid',
            'firmId': firm_id,
            'pageNumber': page_num,
            'verifiedAt': datetime.now().isoformat()
        }), 200
    
    except Exception as e:
        logger.error(f"Error verifying QR: {str(e)}")
        return jsonify({'error': 'Verification failed'}), 500


@app.route('/api/admin/submissions', methods=['GET'])
def admin_submissions():
    """
    Admin dashboard: view all RFQ submissions
    Requires auth token (implement your own)
    """
    
    auth = request.headers.get('Authorization')
    if not auth or auth != f"Bearer {os.getenv('ADMIN_TOKEN', 'default-token')}":
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        submissions = rfq_generator.submissions
        return jsonify({
            'total': len(submissions),
            'submissions': submissions
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/admin/flagged', methods=['GET'])
def admin_flagged():
    """
    Admin: View flagged/suspicious submissions
    (Multiple downloads, shared documents, etc.)
    """
    
    auth = request.headers.get('Authorization')
    if not auth or auth != f"Bearer {os.getenv('ADMIN_TOKEN', 'default-token')}":
        return jsonify({'error': 'Unauthorized'}), 401
    
    flagged = []
    for sub in rfq_generator.submissions:
        # Flag if not downloaded after 24 hours
        created = datetime.fromisoformat(sub['submittedAt'])
        if (datetime.now() - created).days > 1 and not sub['downloadedAt']:
            flagged.append({**sub, 'flagReason': 'No download after 24 hours'})
    
    return jsonify({'flagged': flagged}), 200


def send_rfq_email(to_email, company_name, contact_person, firm_id, download_link):
    """Send RFQ download email"""
    
    try:
        # Email configuration (use environment variables in production)
        sender_email = os.getenv('SMTP_EMAIL', 'rfq@grihosti.xyz')
        sender_password = os.getenv('SMTP_PASSWORD', '')
        smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        smtp_port = int(os.getenv('SMTP_PORT', '587'))
        
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f"Your RFQ Package — 173 Ullon STFL (ID: {firm_id})"
        msg['From'] = sender_email
        msg['To'] = to_email
        
        # HTML email
        html = f"""
        <html>
          <body style="font-family: Arial, sans-serif; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
              <h2 style="color: #1f2937;">Your RFQ Package is Ready</h2>
              
              <p>Dear {contact_person},</p>
              
              <p>Thank you for your interest in <strong>173 Ullon STFL</strong> turnkey construction project.</p>
              
              <p>Your unique RFQ package has been generated and is ready for download. <strong>This document is unique to {company_name}</strong> and contains:</p>
              
              <ul>
                <li>Complete project specifications</li>
                <li>Design brief and technical requirements</li>
                <li>Bill of Quantities (BOQ) template</li>
                <li>Submission instructions</li>
              </ul>
              
              <p><strong>Your Firm ID:</strong> {firm_id}</p>
              <p style="color: #dc2626; font-size: 12px;">
                ⚠️ This ID uniquely identifies your submission for anti-collusion tracking. 
                Each page contains a QR watermark. Sharing this document may result in disqualification.
              </p>
              
              <div style="margin: 30px 0;">
                <a href="{download_link}" style="background: #374151; color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px; display: inline-block;">
                  Download RFQ Package
                </a>
              </div>
              
              <p><strong>Download Details:</strong></p>
              <ul>
                <li>Valid for: 24 hours from this email</li>
                <li>File format: PDF with per-page QR watermarks</li>
                <li>Submission Deadline: December 27, 2026</li>
              </ul>
              
              <p><strong>Pre-Bid Meeting:</strong> December 23, 2026 at 15:00 BST (optional but recommended)</p>
              
              <p>If you have any questions or technical clarifications, please email <strong>rfq@grihosti.xyz</strong></p>
              
              <hr style="margin: 30px 0; border: none; border-top: 1px solid #e5e7eb;">
              
              <p style="font-size: 12px; color: #6b7280;">
                This is an automated message. Please do not reply to this email. 
                For support, contact rfq@grihosti.xyz
              </p>
              
              <p style="font-size: 11px; color: #9ca3af;">
                © 2026 grihosti. Confidential document - unique to {company_name} ({firm_id})
              </p>
            </div>
          </body>
        </html>
        """
        
        part = MIMEText(html, 'html')
        msg.attach(part)
        
        # Send email
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.send_message(msg)
        
        logger.info(f"Email sent to {to_email}")
        return True
    
    except Exception as e:
        logger.error(f"Failed to send email: {str(e)}")
        # In production, queue failed emails for retry
        return False


if __name__ == '__main__':
    # Production: use gunicorn instead
    app.run(debug=False, host='0.0.0.0', port=5000)
