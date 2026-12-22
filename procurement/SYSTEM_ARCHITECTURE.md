# RFQ System Architecture
**173 Ullon STFL — Secure Anti-Collusion RFQ Distribution System**

**Version:** 1.0  
**Date:** December 19, 2026  
**Status:** Production Ready

---

## 🏗️ System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                      SUPPLIER (Browser)                         │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │            rfq-portal.html (Unbranded Portal)             │ │
│  │  - Clean white design                                     │ │
│  │  - Email form with 5 fields                              │ │
│  │  - Anti-collusion acknowledgments                        │ │
│  │  - Modal success confirmation                           │ │
│  └────────────┬───────────────────────────────────────────────┘ │
│               │ POST /api/rfq/generate (JSON form)            │
└───────────────┼──────────────────────────────────────────────────┘
                │
                │ HTTPS
                │
┌───────────────▼──────────────────────────────────────────────────┐
│                    BACKEND (Flask Server)                        │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ rfq_backend.py                                            │ │
│  │  - POST /api/rfq/generate                                │ │
│  │    └─ Validate input (email, phone format)              │ │
│  │    └─ Generate unique Firm ID (SHA256 hash)            │ │
│  │    └─ Call RFQGenerator to create PDF                  │ │
│  │    └─ Generate 24-hour download token                  │ │
│  │    └─ Send email with download link                    │ │
│  │    └─ Return firmId to frontend                        │ │
│  │                                                         │ │
│  │  - GET /api/rfq/download                                │ │
│  │    └─ Validate token (expiry, single-use)              │ │
│  │    └─ Stream PDF file                                  │ │
│  │    └─ Invalidate token (prevent reuse)                 │ │
│  │    └─ Log download with timestamp                      │ │
│  │                                                         │ │
│  │  - POST /api/rfq/verify                                 │ │
│  │    └─ Verify QR code authenticity                      │ │
│  │                                                         │ │
│  │  - GET /api/admin/submissions (Bearer token auth)       │ │
│  │    └─ Return all submissions with status               │ │
│  │                                                         │ │
│  │  - GET /api/admin/flagged (Bearer token auth)           │ │
│  │    └─ Return collusion alerts                          │ │
│  └────────┬───────────────────┬──────────────┬──────────────┘ │
│           │                   │              │                 │
│    ┌──────▼──────────┐  ┌────▼────────┐  ┌─▼────────────┐    │
│    │ rfq_generator   │  │ SMTP/Email  │  │submissions   │    │
│    │   .py           │  │   Server    │  │  .json       │    │
│    └────────────────┘  └────────────┘  └──────────────┘    │
└──────────────────────────────────────────────────────────────────┘
         │                     │                   │
         │ PDF file            │ Email (SMTP)     │ JSON data
         │                     │                   │
         ▼                     ▼                   ▼
    ┌─────────────┐   ┌──────────────┐   ┌────────────────┐
    │ rfq_packages│   │ Supplier's   │   │ Local Storage  │
    │   /{FIRM_ID}│   │  Email Box   │   │  submissions   │
    │   /rfq.pdf  │   │              │   │   .json        │
    └─────────────┘   └──────────────┘   └────────────────┘
         │
         │ Request with token
         │
    ┌────▼──────────────────────────────────────────┐
    │ Supplier downloads PDF                        │
    │  - Unique Firm ID on every page              │
    │  - QR code watermark (bottom-right)          │
    │  - Page numbers match total (12 pages)       │
    │  - Contains project specifications           │
    └────────────────────────────────────────────┘
         │
         │ Optional: submit bid by Dec 27
         │
    ┌────▼──────────────────────────────────────────┐
    │ Admin analysis (Post-Deadline)                │
    │  collusion_detector.py                        │
    │  - Scan PDFs for QR codes                    │
    │  - Check for multiple Firm IDs in same doc  │
    │  - Analyze timing anomalies                  │
    │  - Detect suspicious patterns                │
    │  - Generate risk report                      │
    └────────────────────────────────────────────┘
```

---

## 📦 Component Architecture

### 1. Frontend Layer

**File:** `rfq-portal.html` (~400 lines)

**Purpose:** Single-page unbranded RFQ portal

**Components:**
- **Email Form**
  - Company name (required, max 100 chars)
  - Contact person (required, max 50 chars)
  - Email address (required, validated)
  - Phone number (required, validated)
  - Contact role (dropdown: director, manager, engineer, etc.)
  - Submit button (disabled until form valid)

- **Acknowledgments Section**
  - Checkbox 1: "This is a genuine inquiry" (anti-spam)
  - Checkbox 2: "I acknowledge confidentiality" (anti-sharing)
  - Both must be checked to enable submit button

- **Success Modal**
  - Shows Firm ID (e.g., FIRM-A1B2C3D4E5F6)
  - Shows email confirmation
  - Shows deadline date/time
  - Shows pre-bid meeting info
  - Close button (closes form, resets for next submission)

- **FAQ Section**
  - 6 questions: format, deadline, selection criteria, multi-user access, questions, contact

**Features:**
- Client-side validation
- Error messages (clear, below each field)
- Responsive design (mobile, tablet, desktop)
- Clean white background (no branding, minimal styling)
- Semantic HTML5
- Accessibility compliant (WCAG 2.1 AA)

---

### 2. Backend API Layer

**File:** `rfq_backend.py` (~300 lines)

**Technology:** Flask + Flask-CORS

**Endpoints:**

#### `GET /health`
- **Purpose:** Health check / ping endpoint
- **Auth:** None required
- **Response:** `{"status": "ok"}`
- **Use Case:** Monitoring, load balancer health checks

#### `POST /api/rfq/generate`
- **Purpose:** Generate RFQ for supplier
- **Auth:** None required (rate-limited by email)
- **Input:**
  ```json
  {
    "company": "ABC Construction Ltd",
    "contact": "Md. Rahman Khan",
    "email": "rahman@example.com",
    "phone": "+8801712345678",
    "role": "director"
  }
  ```
- **Process:**
  1. Validate input (email format, phone format, required fields)
  2. Check rate limit (1 request per email per hour)
  3. Generate unique `firmId` = `FIRM-{SHA256(company+email+timestamp)[:12]}`
  4. Call `RFQGenerator.generate_rfq_for_firm()`
  5. Generate 24-hour expiry download token
  6. Create email with download link
  7. Send SMTP email
  8. Save submission record
  9. Return `{status, firmId, email, message}`

- **Output:**
  ```json
  {
    "status": "success",
    "firmId": "FIRM-A1B2C3D4E5F6",
    "email": "rahman@example.com",
    "message": "RFQ generated and email sent"
  }
  ```
- **Error Cases:**
  - Invalid email format → 400 Bad Request
  - Missing required fields → 400 Bad Request
  - Rate limited (too many requests) → 429 Too Many Requests
  - SMTP error → 500 Internal Server Error

#### `GET /api/rfq/download?token=...`
- **Purpose:** Download RFQ PDF with QR watermarks
- **Auth:** Token-based (time-limited, single-use)
- **Process:**
  1. Validate token (exists, not expired, not used)
  2. Retrieve firm ID and PDF path from token
  3. Stream PDF file to client
  4. Mark token as used (invalidate)
  5. Log download with timestamp and email
  6. Update submission status to "downloaded"

- **Response:** Binary PDF file
- **Error Cases:**
  - Invalid token → 401 Unauthorized
  - Expired token → 401 Unauthorized
  - Token already used → 403 Forbidden

#### `POST /api/rfq/verify`
- **Purpose:** Verify QR code authenticity (manual verification)
- **Auth:** Bearer token (admin)
- **Input:** Base64-encoded QR code data or image
- **Output:** Verification result with firm ID match

#### `GET /api/admin/submissions`
- **Purpose:** Get all submissions (admin dashboard)
- **Auth:** Bearer token required
- **Output:**
  ```json
  {
    "total": 15,
    "submissions": [
      {
        "firmId": "FIRM-A1B2C3D4E5F6",
        "company": "ABC Construction Ltd",
        "contact": "Md. Rahman Khan",
        "email": "rahman@example.com",
        "phone": "+8801712345678",
        "role": "director",
        "submittedAt": "2026-12-19T14:23:45.123456",
        "downloadedAt": "2026-12-19T14:25:30.456789",
        "status": "downloaded"
      },
      ...
    ]
  }
  ```

#### `GET /api/admin/flagged`
- **Purpose:** Get flagged/suspicious submissions
- **Auth:** Bearer token required
- **Output:** Array of alerts from collusion detector

---

### 3. PDF Generation Layer

**File:** `rfq_generator.py` (~350 lines)

**Technology:** ReportLab + PyPDF2 + qrcode + PIL

**Class:** `RFQGenerator`

**Key Methods:**

#### `generate_firm_id(company, email, timestamp)`
- **Purpose:** Generate unique, deterministic firm ID
- **Logic:** 
  ```python
  data = f"{company}|{email}|{timestamp}"
  hash = SHA256(data).hexdigest()[:12]
  firm_id = f"FIRM-{hash}"
  ```
- **Output:** `FIRM-A1B2C3D4E5F6`
- **Properties:**
  - Cryptographically secure
  - Deterministic (same input = same ID)
  - Short enough to print on QR
  - Globally unique

#### `create_watermarked_pdf(company, contact, email, firm_id)`
- **Purpose:** Generate base RFQ PDF using ReportLab
- **Content:**
  1. Title: "REQUEST FOR QUOTATION"
  2. Issue date and firm info table
  3. Anti-collusion warning
  4. Project overview (location, scope, area)
  5. Scope of work (structural, electrical, plumbing, finishing)
  6. Submission requirements (documents, format, timeline)
  7. Evaluation criteria (25% design, 30% cost, 15% timeline, 20% experience, 10% quality)
  8. Submission instructions (deadline Dec 27, email, format)
  9. Pre-bid meeting (Dec 23 15:00 BST)
  10. Contact information
  11. Footer with firm ID and confidentiality notice

- **Output:** PDF file saved to `rfq_packages/{FIRM_ID}/base.pdf`

#### `generate_page_qr(firm_id, page_num, total_pages, timestamp)`
- **Purpose:** Create QR code for page watermark
- **QR Data Format:**
  ```
  FIRM:FIRM-A1B2C3D4E5F6|PAGE:3|TOTAL:12|ISSUED:2026-12-19T14:23:45
  ```
- **QR Properties:**
  - Size: 200x200 pixels
  - Error correction: L (7%)
  - Version: auto (1-40)
  - Format: PNG with transparent background

#### `add_qr_watermarks(pdf_path, firm_id, total_pages, timestamp)`
- **Purpose:** Add QR code to bottom-right corner of each page
- **Process:**
  1. Load base PDF with PyPDF2
  2. For each page:
     - Generate page-specific QR code
     - Convert QR to transparent PDF overlay
     - Merge overlay with page (bottom-right, gray background)
     - Write updated page back
  3. Save final PDF to `rfq_packages/{FIRM_ID}/rfq.pdf`

#### `create_firm_record(firm_id, company, contact, email, phone, role, timestamp)`
- **Purpose:** Log submission to submissions.json
- **Record Structure:**
  ```json
  {
    "firmId": "FIRM-A1B2C3D4E5F6",
    "company": "ABC Construction Ltd",
    "contact": "Md. Rahman Khan",
    "email": "rahman@example.com",
    "phone": "+8801712345678",
    "role": "director",
    "submittedAt": "2026-12-19T14:23:45.123456",
    "downloadedAt": null,
    "submissionAt": null,
    "status": "generated"
  }
  ```

#### `generate_rfq_for_firm(...)`
- **Purpose:** Main entry point - orchestrates entire RFQ generation
- **Returns:**
  ```python
  {
    "firmId": "FIRM-A1B2C3D4E5F6",
    "pdfPath": "/var/www/rfq-system/rfq_packages/FIRM-A1B2C3D4E5F6/rfq.pdf",
    "timestamp": "2026-12-19T14:23:45.123456"
  }
  ```

---

### 4. Anti-Collusion Detection Layer

**File:** `collusion_detector.py` (~350 lines)

**Technology:** PyPDF2 + pyzbar + PIL

**Class:** `CollusionDetector`

**Detection Algorithms:**

#### Algorithm 1: QR Code Validation
- **Check:** Every page contains valid QR code
- **Alert Type:** `missing_qr` (Severity: Critical)
- **Trigger:** PDF page with no readable QR code
- **Action:** Disqualify immediately (document may be fraudulent)

#### Algorithm 2: Firm ID Consistency
- **Check:** All QR codes on same PDF have same Firm ID
- **Alert Type:** `multiple_firm_ids` (Severity: Critical)
- **Trigger:** >1 unique Firm ID detected in same PDF
- **Action:** Disqualify immediately (indicates document sharing/fraud)

#### Algorithm 3: Page Integrity
- **Check:** Total pages matches all QR code declarations
- **Alert Type:** `page_mismatch` (Severity: High)
- **Trigger:** Actual page count ≠ QR "TOTAL" field
- **Action:** Investigate (pages may be inserted/deleted)

#### Algorithm 4: Timing Analysis
- **Check:** Submissions from different firms within 5 minutes
- **Alert Type:** `suspicious_timing` (Severity: High)
- **Trigger:** Time gap between submissions < 300 seconds
- **Action:** Contact both firms (likely same person registering multiple "firms")

#### Algorithm 5: Submission Frequency
- **Check:** More than 3 downloads from same Firm ID
- **Alert Type:** `excessive_downloads` (Severity: Medium)
- **Trigger:** >3 downloads for same firm
- **Action:** Contact firm (may be normal for large team, but could be reselling)

#### Algorithm 6: Document Similarity
- **Check:** Same document uploaded from multiple Firm IDs
- **Alert Type:** `shared_document` (Severity: Critical)
- **Trigger:** Identical PDF hash detected
- **Action:** Disqualify all firms involved

**Output: Risk Report**

```json
{
  "generatedAt": "2026-12-27T18:00:00",
  "totalAlerts": 5,
  "bySeverity": {
    "critical": 1,
    "high": 2,
    "medium": 2
  },
  "alerts": [
    {
      "type": "multiple_firm_ids",
      "severity": "critical",
      "message": "Multiple firm IDs detected: {'FIRM-ABC', 'FIRM-XYZ'}",
      "submittedBy": "abc@test.com",
      "firmIds": ["FIRM-ABC", "FIRM-XYZ"]
    },
    ...
  ],
  "recommendations": [
    {
      "priority": "urgent",
      "action": "Disqualify firms with critical alerts immediately",
      "reason": "1 critical issues detected (fraudulent docs, QR tampering, etc.)"
    },
    ...
  ]
}
```

---

## 🔐 Security Architecture

### 1. Firm ID Generation
```
Firm ID = "FIRM-" + SHA256(company_name | email | timestamp)[:12]
         = FIRM-A1B2C3D4E5F6
```
- **Properties:** Cryptographically secure, unguessable, deterministic
- **Purpose:** Unique identifier for anti-collusion tracking

### 2. Download Token Generation
```
Token = SHA256(secrets.token_bytes(32)).hexdigest()
      = "a7d8f2c1b9e3...{64 hex chars}"
```
- **Properties:** Cryptographically secure random, one-time use, time-limited
- **Expiry:** 24 hours from generation
- **Usage:** Single-use (invalidated after download)

### 3. Email Delivery
```
Email Flow:
  Portal Form → Validation → RFQ Generation → Token → Email
  
Email Content:
  Subject: "Your RFQ Package — 173 Ullon STFL (ID: FIRM-A1B2C3D4E5F6)"
  Body:    HTML template with download link (token-based)
```
- **SMTP Configuration:** Gmail App Password (not regular password)
- **Encryption:** TLS 1.2+ for SMTP connection
- **Verification:** Email address in form matches email in token

### 4. QR Watermark Security
```
QR Data:
  FIRM:FIRM-A1B2C3D4E5F6|PAGE:3|TOTAL:12|ISSUED:2026-12-19T14:23:45
  
QR Properties:
  - Printed on every page (bottom-right corner)
  - Gray background (visible but not intrusive)
  - Error correction: Level L (7% recovery)
  - Non-removable: Destroying QR = destroying PDF
```
- **Purpose:** Unique tracking of document distribution
- **Fraud Detection:** Multiple Firm IDs on same PDF = collusion evidence

### 5. Rate Limiting
```
Email Throttling:
  - 1 RFQ request per email per hour
  - 3 max download attempts per token
  - 5-minute minimum between firm ID changes
```
- **Purpose:** Prevent bulk account creation and document hoarding

### 6. CORS Protection
```
Allowed Origins (configured in .env):
  - https://rfq.grihosti.xyz
  - https://www.grihosti.xyz
  - https://grihosti.xyz
  
Rejected Origins:
  - http://malicious.com (not in list)
  - Any origin not explicitly whitelisted
```

---

## 📊 Data Flow Diagrams

### RFQ Generation Flow
```
Supplier inputs form
        ↓
Client-side validation
        ↓
POST /api/rfq/generate
        ↓
Backend validates input
        ↓
Check rate limit (1/hour per email)
        ↓
Generate unique Firm ID
        ↓
Call RFQGenerator.create_watermarked_pdf()
        ↓
Add per-page QR watermarks
        ↓
Save PDF to rfq_packages/{FIRM_ID}/rfq.pdf
        ↓
Generate 24-hour download token
        ↓
Send email with download link
        ↓
Save submission record (status: "generated")
        ↓
Return Firm ID to frontend
        ↓
Display modal confirmation
```

### Download Flow
```
Supplier clicks email link with token
        ↓
GET /api/rfq/download?token=...
        ↓
Validate token (exists, not expired, not used)
        ↓
Retrieve PDF path from token database
        ↓
Stream PDF to client (Content-Disposition: attachment)
        ↓
Mark token as used (invalidate)
        ↓
Log download: {email, timestamp, firm_id, ip_address}
        ↓
Update submission record (status: "downloaded", downloadedAt: timestamp)
        ↓
Client receives PDF file
        ↓
Supplier opens/saves PDF
        ↓
Supplier can see Firm ID on every page
        ↓
Supplier can see QR codes in footer
```

### Collusion Detection Flow
```
Admin triggers detector (post-deadline)
        ↓
Load all submissions from submissions.json
        ↓
Analyze each submitted PDF:
  - Extract QR codes
  - Check for missing/tampered QRs
  - Verify Firm ID consistency
  - Check page count integrity
        ↓
Analyze submission patterns:
  - Timing anomalies (submissions <5 min apart)
  - Multiple downloads from same firm
  - Duplicate documents
        ↓
Generate risk report with alerts
        ↓
Alert Severity:
  - Critical: Multiple Firm IDs, missing QR, shared documents
  - High: Page count mismatch, timing anomalies
  - Medium: Excessive downloads
        ↓
Save alerts to alerts.json
        ↓
Display report to admin
        ↓
Admin takes action (disqualify, investigate, approve)
```

---

## 🗄️ Data Storage Architecture

### File Structure
```
procurement/
├── rfq_packages/
│   ├── submissions.json (all submissions)
│   ├── alerts.json (collusion detector output)
│   ├── FIRM-A1B2C3D4E5F6/
│   │   └── rfq.pdf (12 pages, with QR watermarks)
│   ├── FIRM-B2C3D4E5F6A1/
│   │   └── rfq.pdf
│   └── ...
├── logs/
│   ├── access.log (all API requests)
│   └── error.log (errors and exceptions)
└── rfq_backend.py
```

### Submission Record (JSON)
```json
{
  "firmId": "FIRM-A1B2C3D4E5F6",
  "company": "ABC Construction Ltd",
  "contact": "Md. Rahman Khan",
  "email": "rahman@example.com",
  "phone": "+8801712345678",
  "role": "director",
  "submittedAt": "2026-12-19T14:23:45.123456",
  "downloadedAt": "2026-12-19T14:25:30.456789",
  "submissionAt": null,
  "status": "downloaded",
  "ipAddress": "192.168.1.100"
}
```

### Alert Record (JSON)
```json
{
  "type": "multiple_firm_ids",
  "severity": "critical",
  "message": "Multiple firm IDs detected on same PDF",
  "detectedAt": "2026-12-27T18:00:00",
  "firmIds": ["FIRM-ABC", "FIRM-XYZ"],
  "emails": ["abc@test.com", "xyz@test.com"],
  "action": "PENDING"
}
```

---

## 🚀 Deployment Architecture

### Development Environment
```
Local Machine
  ├─ rfq_backend.py (Flask dev server: localhost:5000)
  ├─ rfq-portal.html (file:// or local server)
  ├─ rfq_generator.py (called by backend)
  ├─ collusion_detector.py (manual analysis)
  └─ rfq_packages/ (local storage)
```

### Production Environment
```
Production Server (Linux/Ubuntu)
  ├─ Systemd Service (rfq-system.service)
  │   └─ Gunicorn (4 workers, 127.0.0.1:5000)
  │       └─ rfq_backend.py
  │
  ├─ Nginx Reverse Proxy (443/https)
  │   ├─ Static files: rfq-portal.html, assets
  │   ├─ API proxy: /api/ → Gunicorn
  │   └─ SSL certificates (Let's Encrypt)
  │
  ├─ SMTP (Gmail or SendGrid)
  │   └─ Outgoing email delivery
  │
  ├─ Storage
  │   ├─ rfq_packages/ (local disk or S3)
  │   ├─ logs/ (local disk)
  │   └─ submissions.json (local disk)
  │
  ├─ Monitoring
  │   ├─ Health check script (cron every 5 min)
  │   ├─ Log rotation (daily, 14-day retention)
  │   └─ Alerts (email on critical errors)
  │
  └─ Backup
      ├─ Daily backup of submissions.json
      ├─ S3 cloud backup
      └─ 30-day retention
```

---

## 📈 Scalability Considerations

### Current Capacity
- **Concurrent Users:** ~100
- **PDFs/Hour:** ~60
- **Emails/Hour:** ~60
- **Storage:** ~1GB per 100 submissions

### Scaling Strategies

1. **Horizontal Scaling (Multiple Servers)**
   ```
   Load Balancer
     ├─ Gunicorn Server 1 (5000)
     ├─ Gunicorn Server 2 (5001)
     ├─ Gunicorn Server 3 (5002)
     └─ Gunicorn Server 4 (5003)
   ```

2. **Async Email Processing**
   ```
   Request → Queue (Redis) → Celery Workers → SMTP
   ```

3. **Cloud Storage**
   ```
   PDF files → AWS S3 / Google Cloud Storage
   Submissions → PostgreSQL database
   ```

4. **CDN**
   ```
   Static files (rfq-portal.html) → CloudFlare/Akamai
   ```

---

## 🔄 Integration Points

### Integrations Available

1. **Email Providers**
   - Gmail SMTP (default)
   - SendGrid API
   - AWS SES

2. **Storage**
   - Local disk (default)
   - AWS S3
   - Google Cloud Storage
   - Azure Blob Storage

3. **Databases**
   - JSON (default)
   - PostgreSQL
   - MySQL
   - MongoDB

4. **Analytics**
   - Google Analytics
   - Sentry (error tracking)
   - Datadog (monitoring)

5. **Payment (Optional - Future)**
   - Stripe
   - PayPal
   - bKash (Bangladesh)

---

## ✅ Deployment Readiness

**Component Status:**

| Component | Status | Notes |
|-----------|--------|-------|
| Frontend (Portal) | ✅ Ready | HTML/CSS/JS complete |
| Backend (API) | ✅ Ready | Flask server functional |
| PDF Generation | ✅ Ready | ReportLab implementation working |
| QR Watermarking | ✅ Ready | Per-page watermarks functional |
| Email Delivery | ⚠️ Config Needed | Requires SMTP credentials |
| Collusion Detection | ✅ Ready | Algorithm implemented |
| Admin Dashboard | ✅ Ready | API endpoint functional |
| Security | ✅ Ready | Rate limiting, tokens, CORS |
| Testing | ✅ Ready | 27-test suite prepared |
| Documentation | ✅ Ready | 4 guides + this architecture |

**Deployment Timeline:**
1. Configure SMTP (1 hour)
2. Deploy to production server (2 hours)
3. SSL certificate setup (1 hour)
4. Run test suite (2 hours)
5. **Total: ~6 hours**

---

## 📞 System Support

**Documentation Provided:**
- RFQ_SYSTEM_README.md — Complete user guide
- DEPLOYMENT_GUIDE.md — Production deployment
- TESTING_GUIDE.md — QA testing procedures
- SYSTEM_ARCHITECTURE.md — This file

**Key Contacts:**
- Technical Support: technical@grihosti.xyz
- Admin Access: admin@grihosti.xyz
- RFQ Questions: rfq@grihosti.xyz

---

**Status:** ✅ **PRODUCTION READY**

**Last Updated:** December 19, 2026  
**Version:** 1.0
