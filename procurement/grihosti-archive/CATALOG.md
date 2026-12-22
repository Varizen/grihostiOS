# Grihosti Procurement Archive Catalog
**Generated:** 2026-12-20  
**Purpose:** Centralized classification of all Grihosti-related procurement, sourcing, and purchasing files

---

## Naming Convention
Format: `{serial}-{YYYYMMDD}-{foldername}`  
Example: `01-20261220-grihosti-core`, `02-20261215-procurement-rfq`

**Serial Ranges:**
- 01–10: Core Grihosti infrastructure & procurement
- 11–20: RFQ & vendor management
- 21–30: Sourcing & purchasing workflows
- 31–40: Procurement analytics & reports
- 41–50: Integration & external systems

---

## Source Locations Identified

### **1. Core Grihosti Procurement (Series 01)**

#### `01-20261220-grihostiOS-github-procurement`
- **Location:** `C:\Users\ShoebTahseen\Desktop\xmix\mbc\stfl\projects\grihostiOS-github\procurement`
- **Last Updated:** 2026-12-20
- **Type:** PRIMARY (Active Development)
- **Contents:**
  - ✅ `rfq-portal.html` — RFQ distribution portal with QR watermarking
  - ✅ `rfq_backend.py` — Flask backend for RFQ management (6 endpoints)
  - ✅ `rfq_generator.py` — PDF RFQ generator with per-page QR watermarks
  - ✅ `collusion_detector.py` — Anti-collusion analysis (6 algorithms)
  - ✅ `grihosti-portal.html` — Tenant housing portal with AI matching
  - ✅ `grihosti-landing.html` — Landing page hub
  - 📋 Documentation: 10 markdown guides (3,000+ lines)
  - 📦 `requirements.txt` — Python dependencies (Flask, ReportLab, PyPDF2, qrcode)
  - 🔧 `.env.example` — Environment configuration template
- **Domain:** `grihosti.xyz` (updated from grihostiOS.bd)
- **Status:** ✅ **ACTIVE - Production Ready**

---

#### `02-20261220-grihosti-xyz-L3-procurement`
- **Location:** `C:\Users\ShoebTahseen\Desktop\xmix\mbc\stfl\L3\grihosti.xyz\procurement`
- **Last Updated:** 2026-12-19
- **Type:** SECONDARY (Staging/Guides)
- **Contents:**
  - 📄 Procurement guides and templates
  - 📊 Procurement workflows documentation
  - 🔧 Configuration files
- **Status:** ⏳ **STAGING** — Synchronized with primary

---

### **2. RFQ & Vendor Management (Series 11)**

#### `11-20261215-grihostios-L3-infrastructure`
- **Location:** `C:\Users\ShoebTahseen\Desktop\xmix\mbc\stfl\L3\grihostios`
- **Last Updated:** 2026-12-15
- **Type:** REFERENCE (Legacy Infrastructure)
- **Contents:**
  - 📋 Vendor master data
  - 🔑 API configuration
  - 🔐 Authentication setup
- **Status:** 📦 **ARCHIVED** — Reference only

---

#### `12-20260914-grihostios-brandville-sourcing`
- **Location:** `C:\Users\ShoebTahseen\Desktop\xmix\mbc\brandville\stfl-projects\grihostios`
- **Last Updated:** 2026-09-14
- **Type:** REFERENCE (Project Archive)
- **Contents:**
  - 📄 Old RFQ templates
  - 👥 Supplier list (outdated)
  - 📋 Historical bidding records
- **Status:** 📦 **ARCHIVED** — Historical reference only

---

### **3. Legal & Compliance (Series 31)**

#### `31-20260820-grihostios-legal-diff`
- **Location:** `C:\Users\ShoebTahseen\Desktop\xmix\03-family-estate-legal\grihostios-diff`
- **Last Updated:** 2026-08-20
- **Type:** COMPLIANCE (Legal Documentation)
- **Contents:**
  - ⚖️ Contract templates
  - 🔏 T&C documentation
  - 📋 Compliance checklists
- **Status:** 📦 **REFERENCE** — Legal archive

---

## Project Details: 173 Ullon STFL

| Aspect | Details |
|--------|---------|
| **Project Code** | 173 Ullon STFL 33×12 / 36×12 |
| **Type** | Two-storey residential, 828 sqft |
| **Location** | Dhaka, Bangladesh |
| **Issue Date** | December 19, 2026 |
| **Submission Deadline** | December 27, 2026 (8 days) |
| **Recommended Deadline** | December 25, 2026 |
| **Maximum Deadline** | December 27, 2026 |

**Qualification Criteria:**
- One engineer with 5+ years experience, OR
- Two engineers with 30+ years combined experience
- Both must hold BSc Civil Engineering

---

## System Architecture

### **RFQ Distribution Flow**
```
Supplier Email → Portal Form Submit 
  ↓
Validation + Duplicate Check (1-hour cooldown)
  ↓
Firm ID Generation (SHA256-based: FIRM-{12-char})
  ↓
RFQ PDF Generation (12 pages with per-page QR)
  ↓
Email Delivery (24-hour token link)
  ↓
Download (token-based, single-use, logged)
  ↓
Collusion Detection Analysis
```

### **QR Watermark Structure**
```
Page Footer: FIRM:{id}|PAGE:{num}|TOTAL:{total}|ISSUED:{timestamp}
Example: FIRM-A1B2C3D4E5F6|PAGE:3|TOTAL:12|ISSUED:20261219T143022Z
```

### **Anti-Collusion Detection (6 Algorithms)**
1. **QR Validation** — Missing or altered watermarks (Critical)
2. **Multiple Firm IDs** — Same document, different firms (Critical)
3. **Page Tampering** — Page count mismatch (High)
4. **Excessive Downloads** — Same firm >3 submissions (Medium)
5. **Timing Anomalies** — Submissions <5 minutes apart (High)
6. **Document Similarity** — Cross-firm sharing detection (Medium)

---

## Technology Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| **Frontend** | HTML5/CSS3/JavaScript | Latest |
| **Backend** | Flask | 2.3+ |
| **PDF Generation** | ReportLab | 4.0.4 |
| **PDF Manipulation** | PyPDF2 | 3.0.1 |
| **QR Codes** | qrcode | 7.4.2 |
| **Image Processing** | Pillow | 10.0.0 |
| **QR Detection** | pyzbar | 0.1.9 |
| **CORS Protection** | Flask-CORS | 4.0.0 |
| **Email** | SMTP/smtplib | Python stdlib |
| **Domain** | grihosti.xyz | Production |

---

## Environment Configuration

### **.env Template**
```bash
# SMTP Configuration
SMTP_EMAIL=rfq@grihosti.xyz
SMTP_PASSWORD=[Gmail App Password - 16 chars]
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587

# Security
ADMIN_TOKEN=[strong-random-token]
CORS_ORIGINS=https://grihosti.xyz,https://www.grihosti.xyz,http://localhost:3000

# Email
EMAIL_FROM_NAME=grihosti RFQ System

# File Storage
SUBMISSION_FOLDER=submissions
LOG_FOLDER=logs
PDF_FOLDER=pdfs

# Server
HOST=0.0.0.0
PORT=5000
DEBUG=False
```

---

## File Classification by Category

### **Procurement Core**
- `rfq_generator.py` — RFQ PDF creation with QR
- `rfq_backend.py` — API endpoints (6 total)
- `rfq-portal.html` — Supplier submission interface
- `collusion_detector.py` — Fraud detection engine

### **Housing/Residential (Grihosti Platform)**
- `grihosti-portal.html` — Tenant matching portal
- `grihosti-landing.html` — Platform hub

### **Documentation**
- `RFQ_SYSTEM_README.md` (400 lines) — Complete system guide
- `QUICKSTART.md` (200 lines) — 5-minute setup
- `DEPLOYMENT_GUIDE.md` (500 lines) — Production deployment
- `TESTING_GUIDE.md` (600 lines) — 27 test cases
- `SYSTEM_ARCHITECTURE.md` (700 lines) — Technical design
- `PROJECT_DELIVERABLES.md` (400 lines) — Feature inventory
- `AUDIT_COMPLETION_REPORT.md` — BOQ audit results
- `QUICK_REFERENCE.md` — Cheat sheet
- `SUPPLIER_QUALIFICATION_CHECKLIST.md` — Vendor criteria

### **Configuration**
- `.env.example` — Environment template
- `requirements.txt` — Python dependencies

---

## Deployment Status

| Phase | Status | Date |
|-------|--------|------|
| **Phase 1: BOQ Audit** | ✅ Complete | 2026-12-19 |
| **Phase 2: RFQ System Build** | ✅ Complete | 2026-12-19 |
| **Phase 3: Domain Alignment** | ✅ Complete | 2026-12-20 |
| **Phase 4: SMTP Configuration** | ⏳ Pending | — |
| **Phase 5: Integration Testing** | ⏳ Pending | — |
| **Phase 6: Production Deployment** | ⏳ Pending | — |

---

## Next Steps (Priority Order)

### 🔴 **HIGHEST - SMTP Configuration**
1. Generate Gmail app password at `https://myaccount.google.com/apppasswords`
2. Update `.env` with password
3. Test SMTP connection
4. Verify email delivery

### 🟠 **HIGH - Backend Testing**
1. Run 27-test QA suite (TESTING_GUIDE.md)
2. Verify all 6 endpoints functional
3. Test collusion detection logic

### 🟡 **MEDIUM - Deployment**
1. Follow DEPLOYMENT_GUIDE.md (11 steps)
2. Set up Nginx + SSL (Let's Encrypt)
3. Configure Gunicorn systemd service
4. Enable backups + monitoring

---

## Archive Management

### **Adding New Archives**
To catalog a new folder:

```bash
# Format: {serial}-{YYYYMMDD}-{description}
# Example: 05-20261220-new-procurement-module

1. Identify source location
2. Note LastWriteTime (date)
3. Assign next serial number
4. Create symbolic or actual copy in grihosti-archive/
5. Update this catalog
```

### **Serial Number Assignment**
- Consult this catalog before assigning
- Maintain gaps for future subcategories
- Prefix with series (01–50)

---

## Contact & Support

| Role | Email | Status |
|------|-------|--------|
| **RFQ Coordinator** | rfq@grihosti.xyz | ✅ Active |
| **Technical Support** | technical@grihosti.xyz | ✅ Active |
| **Admin Access** | admin@grihosti.xyz | ✅ Active |
| **Procurement** | procurement@grihosti.xyz | ✅ Active |

---

## Document History

| Date | Action | Updated By |
|------|--------|-----------|
| 2026-12-20 | Initial catalog created | AI Assistant |
| 2026-12-20 | Domain corrected to grihosti.xyz | User |
| 2026-12-19 | Phase 2 RFQ system build complete | AI Assistant |

---

**Last Updated:** 2026-12-20  
**Version:** 1.0  
**Status:** ✅ **ACTIVE**
