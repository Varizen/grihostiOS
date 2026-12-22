# RFQ System Testing Guide
**Comprehensive Test Suite for 173 Ullon STFL RFQ Portal**

**Version:** 1.0  
**Date:** December 19, 2026  
**Tester Role:** QA Lead / System Administrator

---

## 📋 Test Environment Setup

### Prerequisites
- Python 3.8+
- Virtual environment active
- All dependencies installed: `pip install -r requirements.txt`
- `.env` configured with SMTP credentials
- Test email account ready (e.g., test@grihosti.xyz)

### Starting the System

```bash
# Activate virtual environment (Windows)
.venv\Scripts\activate

# Activate virtual environment (Linux/Mac)
source venv/bin/activate

# Start backend server
python rfq_backend.py

# In another terminal, verify it's running
curl http://localhost:5000/health
# Expected: 200 OK
```

---

## 🧪 Unit Tests

### Test 1: Health Check

**Objective:** Verify backend is running and responding

```bash
curl -X GET http://localhost:5000/health -v
```

**Expected Response:**
```
HTTP/1.1 200 OK
Content-Type: application/json

{"status": "ok"}
```

**Result:** ✅ Pass / ❌ Fail

---

### Test 2: RFQ Generation - Valid Request

**Objective:** Generate RFQ for valid supplier

```bash
curl -X POST http://localhost:5000/api/rfq/generate \
  -H "Content-Type: application/json" \
  -d '{
    "company": "ABC Construction Ltd",
    "contact": "Md. Rahman Khan",
    "email": "test-abc@example.com",
    "phone": "+8801712345678",
    "role": "director"
  }' -v
```

**Expected Response:**
```json
{
  "status": "success",
  "firmId": "FIRM-A1B2C3D4E5F6",
  "email": "test-abc@example.com",
  "message": "RFQ generated and email sent"
}
```

**Checks:**
- [ ] HTTP 200 response
- [ ] firmId format correct (FIRM-{12 chars})
- [ ] Email sent to test-abc@example.com
- [ ] submission.json updated with entry

**Result:** ✅ Pass / ❌ Fail

---

### Test 3: RFQ Generation - Duplicate Request (Rate Limiting)

**Objective:** Verify duplicate requests within 1 hour are blocked

```bash
# Same email, submitted twice within 60 minutes

# First request (from Test 2)
# Already done

# Second request
curl -X POST http://localhost:5000/api/rfq/generate \
  -H "Content-Type: application/json" \
  -d '{
    "company": "XYZ Builders",
    "contact": "John Smith",
    "email": "test-abc@example.com",
    "phone": "+8801787654321",
    "role": "manager"
  }'
```

**Expected Response:**
```json
{
  "status": "error",
  "message": "Please wait 1 hour before requesting another RFQ"
}
```

**Checks:**
- [ ] HTTP 429 (Too Many Requests) response
- [ ] Error message clear
- [ ] No second RFQ generated

**Result:** ✅ Pass / ❌ Fail

---

### Test 4: RFQ Generation - Invalid Email

**Objective:** Reject malformed email addresses

```bash
curl -X POST http://localhost:5000/api/rfq/generate \
  -H "Content-Type: application/json" \
  -d '{
    "company": "Test Company",
    "contact": "Test User",
    "email": "not-an-email",
    "phone": "+8801712345678",
    "role": "director"
  }'
```

**Expected Response:**
```json
{
  "status": "error",
  "message": "Invalid email format"
}
```

**Checks:**
- [ ] HTTP 400 (Bad Request) response
- [ ] No RFQ generated
- [ ] No email sent

**Result:** ✅ Pass / ❌ Fail

---

### Test 5: RFQ Generation - Missing Required Fields

**Objective:** Validate all required fields are present

```bash
# Missing "phone" field
curl -X POST http://localhost:5000/api/rfq/generate \
  -H "Content-Type: application/json" \
  -d '{
    "company": "Test Company",
    "contact": "Test User",
    "email": "test@example.com",
    "role": "director"
  }'
```

**Expected Response:**
```json
{
  "status": "error",
  "message": "Missing required field: phone"
}
```

**Checks:**
- [ ] HTTP 400 response
- [ ] Error message identifies missing field
- [ ] No RFQ generated

**Result:** ✅ Pass / ❌ Fail

---

### Test 6: Download with Valid Token

**Objective:** Download RFQ with valid token

```bash
# From Test 2, extract token from email or simulated token

# Generate test token
TOKEN=$(python3 -c "
import hashlib
import secrets
token = hashlib.sha256(secrets.token_bytes(32)).hexdigest()[:32]
print(token)
")

echo "Token: $TOKEN"

# Download RFQ
curl -X GET "http://localhost:5000/api/rfq/download?token=$TOKEN" \
  -o test_rfq.pdf -v
```

**Expected Response:**
- PDF file downloaded successfully
- File size > 50 KB

**Checks:**
- [ ] HTTP 200 response
- [ ] Content-Type: application/pdf
- [ ] PDF file created locally
- [ ] PDF can be opened

**Result:** ✅ Pass / ❌ Fail

---

### Test 7: Download with Expired Token

**Objective:** Reject expired download tokens

```bash
# Create expired token
EXPIRED_TOKEN=$(python3 -c "
from datetime import datetime, timedelta
import json
import hashlib

# Simulate old token from before 24-hour window
print('expired_token_1234567890')
")

curl -X GET "http://localhost:5000/api/rfq/download?token=$EXPIRED_TOKEN" -v
```

**Expected Response:**
```json
{
  "status": "error",
  "message": "Download link has expired"
}
```

**Checks:**
- [ ] HTTP 401 (Unauthorized) response
- [ ] No file downloaded
- [ ] Error message clear

**Result:** ✅ Pass / ❌ Fail

---

### Test 8: Download Token Single-Use Enforcement

**Objective:** Verify token can only be used once

```bash
# Using same token from Test 6

# First download (Test 6) - should succeed
curl -X GET "http://localhost:5000/api/rfq/download?token=$TOKEN" \
  -o test_rfq_first.pdf

# Second download with same token - should fail
curl -X GET "http://localhost:5000/api/rfq/download?token=$TOKEN" -v
```

**Expected Response (second attempt):**
```json
{
  "status": "error",
  "message": "Token already used or invalid"
}
```

**Checks:**
- [ ] First download succeeds
- [ ] Second download fails
- [ ] Token marked as used in database

**Result:** ✅ Pass / ❌ Fail

---

### Test 9: QR Code Verification

**Objective:** Verify QR watermarks are on PDF

```bash
# From previous download, analyze PDF for QR codes
python3 << 'EOF'
from collusion_detector import CollusionDetector
import sys

detector = CollusionDetector()
alerts = detector.analyze_submission('test_rfq_first.pdf', 'test-abc@example.com')

if not alerts:
    print("✅ No alerts - QR codes present and valid")
else:
    for alert in alerts:
        print(f"❌ Alert: {alert['type']} - {alert['message']}")

EOF
```

**Expected Output:**
```
✅ No alerts - QR codes present and valid
```

**Checks:**
- [ ] QR codes detected on pages
- [ ] QR format correct
- [ ] Firm ID matches submission
- [ ] Page numbers sequential

**Result:** ✅ Pass / ❌ Fail

---

### Test 10: Admin Submissions List

**Objective:** Retrieve all submissions via admin endpoint

```bash
ADMIN_TOKEN="your-secret-admin-token"

curl -X GET http://localhost:5000/api/admin/submissions \
  -H "Authorization: Bearer $ADMIN_TOKEN" -v
```

**Expected Response:**
```json
{
  "total": 1,
  "submissions": [
    {
      "firmId": "FIRM-A1B2C3D4E5F6",
      "company": "ABC Construction Ltd",
      "email": "test-abc@example.com",
      "submittedAt": "2026-12-19T14:23:45.123456",
      "downloadedAt": "2026-12-19T14:25:30.456789",
      "status": "downloaded"
    }
  ]
}
```

**Checks:**
- [ ] HTTP 200 response
- [ ] Contains at least 1 submission from previous tests
- [ ] Submission has correct data
- [ ] Timestamps are valid ISO format

**Result:** ✅ Pass / ❌ Fail

---

### Test 11: Admin Authentication - Invalid Token

**Objective:** Reject invalid admin tokens

```bash
curl -X GET http://localhost:5000/api/admin/submissions \
  -H "Authorization: Bearer invalid-token" -v
```

**Expected Response:**
```json
{
  "status": "error",
  "message": "Unauthorized"
}
```

**Checks:**
- [ ] HTTP 401 (Unauthorized) response
- [ ] No data returned
- [ ] Error message present

**Result:** ✅ Pass / ❌ Fail

---

### Test 12: Admin Authentication - Missing Token

**Objective:** Reject requests without auth token

```bash
curl -X GET http://localhost:5000/api/admin/submissions -v
```

**Expected Response:**
```json
{
  "status": "error",
  "message": "Missing authorization header"
}
```

**Checks:**
- [ ] HTTP 401 response
- [ ] No data returned
- [ ] Error message present

**Result:** ✅ Pass / ❌ Fail

---

## 🧬 Integration Tests

### Test 13: End-to-End Flow (Portal → Email → Download)

**Objective:** Complete user journey from portal submission to PDF download

**Steps:**

1. **Portal Form Submission**
```bash
# Submit form via portal (simulate form data)
curl -X POST http://localhost:5000/api/rfq/generate \
  -H "Content-Type: application/json" \
  -d '{
    "company": "Integration Test Company",
    "contact": "Test Engineer",
    "email": "integration-test@example.com",
    "phone": "+8801712345678",
    "role": "engineer"
  }'
```

**Expected:** firmId received

2. **Email Delivery**
```bash
# Check email inbox for download link
# (Manual step - check email account)
```

**Expected:** Email received with download link and 24-hour expiry notice

3. **Download**
```bash
# Extract token from email link and download
# (Manual or simulated)
```

**Expected:** PDF downloaded successfully with QR watermarks

4. **Verification**
```bash
# Verify PDF contains correct data
python3 << 'EOF'
from PyPDF2 import PdfReader

with open('integration_test.pdf', 'rb') as f:
    reader = PdfReader(f)
    print(f"Pages: {len(reader.pages)}")
    print("✅ PDF readable and has pages")
EOF
```

**Expected:** PDF readable, contains expected number of pages

**Result:** ✅ Pass / ❌ Fail

---

### Test 14: Collusion Detection - Multiple Firm IDs

**Objective:** Detect document with multiple firm IDs

```bash
# Simulate file with multiple QR codes
# (For manual testing or mock data)

python3 << 'EOF'
from collusion_detector import CollusionDetector

detector = CollusionDetector()
# Simulate submission with multiple firm IDs
alerts = detector.detect_cross_firm_sharing()

for alert in alerts:
    if alert.get('severity') == 'critical':
        print(f"✅ Correctly detected: {alert['type']}")
EOF
```

**Expected:** Critical alert generated for multiple firm IDs

**Result:** ✅ Pass / ❌ Fail

---

### Test 15: Collusion Detection - Suspicious Timing

**Objective:** Detect rapid-fire submissions (likely collusion)

```bash
# Generate 2 submissions within 5 minutes
# Then run detector

python3 rfq_generator.py  # First submission
# Wait 2 minutes
python3 rfq_generator.py  # Second submission

# Run detector
python3 collusion_detector.py
```

**Expected Output:**
```
ALERT SUMMARY:
  🟠 High: 1

ALERTS:
1. [HIGH] suspicious_timing
   Two submissions 120 seconds apart (likely same person)
```

**Checks:**
- [ ] Alert generated
- [ ] Severity marked as "high"
- [ ] Time difference calculated correctly

**Result:** ✅ Pass / ❌ Fail

---

## 🔐 Security Tests

### Test 16: SQL Injection Protection

**Objective:** Verify input sanitization

```bash
curl -X POST http://localhost:5000/api/rfq/generate \
  -H "Content-Type: application/json" \
  -d '{
    "company": "'; DROP TABLE submissions; --",
    "contact": "Test",
    "email": "test@example.com",
    "phone": "+8801712345678",
    "role": "director"
  }'
```

**Expected:** Request handled safely, no database damage

**Checks:**
- [ ] No error 500 response
- [ ] Database intact
- [ ] Submissions table still present

**Result:** ✅ Pass / ❌ Fail

---

### Test 17: XSS Protection

**Objective:** Verify script injection attempts are blocked

```bash
curl -X POST http://localhost:5000/api/rfq/generate \
  -H "Content-Type: application/json" \
  -d '{
    "company": "<script>alert(\"XSS\")</script>",
    "contact": "Test",
    "email": "test@example.com",
    "phone": "+8801712345678",
    "role": "director"
  }'
```

**Expected:** Script tags sanitized or rejected

**Checks:**
- [ ] No XSS payload in email
- [ ] PDF renders safely (no script execution)
- [ ] Admin dashboard displays safely

**Result:** ✅ Pass / ❌ Fail

---

### Test 18: CORS Protection

**Objective:** Verify only approved origins can access API

```bash
curl -X OPTIONS http://localhost:5000/api/rfq/generate \
  -H "Origin: https://malicious.com" \
  -H "Access-Control-Request-Method: POST" -v
```

**Expected Response:**
```
Access-Control-Allow-Origin: (not present for malicious domain)
```

**Checks:**
- [ ] No CORS header for unauthorized origin
- [ ] Request rejected or limited

**Result:** ✅ Pass / ❌ Fail

---

## 📊 Performance Tests

### Test 19: Load Test - 100 Concurrent Requests

**Objective:** Verify system handles load

```bash
# Install Apache Bench
# sudo apt install apache2-utils

ab -n 100 -c 10 http://localhost:5000/health
```

**Expected:**
- Requests/sec: > 50
- Failed requests: 0
- Response time: < 100ms average

**Result:** ✅ Pass / ❌ Fail

---

### Test 20: PDF Generation Performance

**Objective:** Measure PDF generation time

```bash
time python3 << 'EOF'
from rfq_generator import RFQGenerator

gen = RFQGenerator()
for i in range(10):
    result = gen.generate_rfq_for_firm(
        f"Company {i}",
        "Contact",
        f"email{i}@test.com",
        "+8801712345678",
        "director"
    )
    print(f"Generated {result['firmId']}")
EOF
```

**Expected:**
- 10 PDFs generated in < 60 seconds
- Average: ~6 seconds per PDF

**Result:** ✅ Pass / ❌ Fail

---

## 📧 Email Tests

### Test 21: Email Delivery

**Objective:** Verify emails are sent with correct content

```bash
# Generate RFQ and check email
curl -X POST http://localhost:5000/api/rfq/generate \
  -H "Content-Type: application/json" \
  -d '{
    "company": "Email Test Company",
    "contact": "Test User",
    "email": "your-test-email@gmail.com",
    "phone": "+8801712345678",
    "role": "director"
  }'

# Check inbox for email
```

**Expected Email Content:**
- [ ] Subject contains "Your RFQ Package"
- [ ] Contains Firm ID
- [ ] Contains download link
- [ ] Contains submission deadline
- [ ] Contains 24-hour expiry notice
- [ ] Contains pre-bid meeting date/time
- [ ] HTML formatting looks good
- [ ] All links are clickable

**Result:** ✅ Pass / ❌ Fail

---

### Test 22: Email Template Customization

**Objective:** Verify custom email templates work

Edit `rfq_backend.py` email template and verify:
- [ ] Custom subject line used
- [ ] Custom greeting text appears
- [ ] All variables ({{firm_id}}, {{deadline}}) are replaced
- [ ] No template placeholder text visible

**Result:** ✅ Pass / ❌ Fail

---

## 🌐 UI/UX Tests

### Test 23: Portal Form Validation - Client Side

**Objective:** Verify frontend form validation

**Test Cases:**
1. Submit empty form
   - [ ] Form doesn't submit
   - [ ] Error message appears below submit button

2. Enter invalid email
   - [ ] Email field shows error
   - [ ] Submit button remains disabled

3. Enter invalid phone
   - [ ] Phone field shows error
   - [ ] Submit button remains disabled

4. Uncheck acknowledgments
   - [ ] Submit button disabled
   - [ ] Tooltip/message explains why

**Result:** ✅ Pass / ❌ Fail

---

### Test 24: Portal Modal Confirmation

**Objective:** Verify success modal displays correctly

After successful form submission:
- [ ] Modal appears with Firm ID
- [ ] Firm ID format is correct (FIRM-{12chars})
- [ ] Modal has "Close" button
- [ ] Modal has "Download RFQ" button (if email link available)
- [ ] Download link opens email or new tab

**Result:** ✅ Pass / ❌ Fail

---

### Test 25: Responsive Design - Mobile

**Objective:** Verify portal works on mobile devices

**Test on:**
- [ ] iPhone 12 (375px width)
- [ ] Android phone (412px width)
- [ ] Tablet (768px width)

**Checks:**
- [ ] Form fields stack vertically
- [ ] No horizontal scroll needed
- [ ] Buttons are touch-friendly (48px+ height)
- [ ] Text is readable (14px+ font)
- [ ] Modal is centered and sized appropriately

**Result:** ✅ Pass / ❌ Fail

---

## 🗂️ Data Integrity Tests

### Test 26: Submission Log Consistency

**Objective:** Verify data saved correctly in submissions.json

```bash
python3 << 'EOF'
import json
from pathlib import Path

# Check submissions.json
submissions_file = Path("rfq_packages/submissions.json")
if submissions_file.exists():
    with open(submissions_file) as f:
        data = json.load(f)
    
    for sub in data:
        # Verify all required fields present
        required = ['firmId', 'company', 'email', 'submittedAt']
        for field in required:
            if field not in sub:
                print(f"❌ Missing field: {field}")
        
        # Verify data types
        if not sub['firmId'].startswith('FIRM-'):
            print(f"❌ Invalid Firm ID: {sub['firmId']}")
    
    print(f"✅ All {len(data)} submissions valid")
else:
    print("❌ submissions.json not found")
EOF
```

**Expected:** All submissions valid, no missing fields

**Result:** ✅ Pass / ❌ Fail

---

### Test 27: PDF File Integrity

**Objective:** Verify generated PDFs are valid and complete

```bash
python3 << 'EOF'
from PyPDF2 import PdfReader
from pathlib import Path
import os

pdf_dir = Path("rfq_packages")
for pdf_file in pdf_dir.glob("*/rfq.pdf"):
    try:
        reader = PdfReader(str(pdf_file))
        pages = len(reader.pages)
        size = os.path.getsize(str(pdf_file))
        
        if pages > 0 and size > 50000:
            print(f"✅ {pdf_file.parent.name}: {pages} pages, {size} bytes")
        else:
            print(f"❌ {pdf_file.parent.name}: Invalid file")
    except Exception as e:
        print(f"❌ {pdf_file.parent.name}: Error - {e}")
EOF
```

**Expected:** All PDFs valid, >10 pages, >50KB

**Result:** ✅ Pass / ❌ Fail

---

## 📋 Final Test Summary

Create a test report:

```
TEST REPORT - 173 Ullon STFL RFQ System
Date: ___________
Tester: ___________

UNIT TESTS:        ___/12 passed
INTEGRATION TESTS: ___/3 passed
SECURITY TESTS:    ___/3 passed
PERFORMANCE TESTS: ___/2 passed
EMAIL TESTS:       ___/2 passed
UI/UX TESTS:       ___/3 passed
DATA TESTS:        ___/2 passed

TOTAL:             ___/27 passed

Overall Status: ✅ READY FOR PRODUCTION / ❌ ISSUES FOUND

Issues Found:
1. ___________
2. ___________

Sign-off: ___________
```

---

**Testing Complete!** 🎉

All tests passed? System is ready for production deployment.

Some tests failed? Log issues and re-test after fixes.
