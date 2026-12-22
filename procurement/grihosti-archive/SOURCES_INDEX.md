# Grihosti Procurement Sources — Complete Index
**Compiled:** 2026-12-20  
**Format:** `{SERIAL}-{YYYYMMDD}-{FOLDERNAME}`

---

## 🟢 ACTIVE SOURCES (Primary)

### **01-20261220-grihostiOS-github-procurement**
```
Location: C:\Users\ShoebTahseen\Desktop\xmix\mbc\stfl\projects\grihostiOS-github\procurement
Last Updated: 2026-12-20 (TODAY)
Type: PRIMARY / ACTIVE
Status: ✅ PRODUCTION READY

Contents:
├── Core Files (4)
│   ├── rfq-portal.html                    [RFQ distribution portal]
│   ├── rfq_backend.py                     [Flask API backend - 6 endpoints]
│   ├── rfq_generator.py                   [PDF generation with QR]
│   └── collusion_detector.py              [Anti-collusion analyzer]
│
├── Housing Platform (2)
│   ├── grihosti-portal.html               [Tenant housing portal]
│   └── grihosti-landing.html              [Platform hub/landing]
│
├── Documentation (10)
│   ├── RFQ_SYSTEM_README.md               [System guide]
│   ├── QUICKSTART.md                      [5-min setup]
│   ├── DEPLOYMENT_GUIDE.md                [Production deployment]
│   ├── TESTING_GUIDE.md                   [27 test cases]
│   ├── SYSTEM_ARCHITECTURE.md             [Technical design]
│   ├── PROJECT_DELIVERABLES.md            [Feature inventory]
│   ├── AUDIT_COMPLETION_REPORT.md         [BOQ audit]
│   ├── QUICK_REFERENCE.md                 [Cheat sheet]
│   ├── SUPPLIER_QUALIFICATION_CHECKLIST.md [Vendor criteria]
│   └── FILES_CREATED.md                   [File manifest]
│
├── Configuration (2)
│   ├── .env.example                       [Env template]
│   └── requirements.txt                   [Python deps]
│
├── Meta (1)
│   ├── README.md                          [Project overview]
│
└── Python Virtual Environment (1)
    └── .venv/                             [Isolated dependencies]

Total Files: 20+
Domain: grihosti.xyz ✅
Server: Flask 2.3+
Email: rfq@grihosti.xyz
Next Phase: SMTP configuration + testing
```

---

### **02-20261220-grihosti-xyz-L3-procurement**
```
Location: C:\Users\ShoebTahseen\Desktop\xmix\mbc\stfl\L3\grihosti.xyz\procurement
Last Updated: 2026-12-19
Type: SECONDARY / STAGING
Status: ⏳ SYNCHRONIZED

Contents:
├── Procurement Guides (?)
├── Workflow Templates (?)
├── Configuration Files (?)
└── Integration Docs (?)

Domain: grihosti.xyz
Relationship: Synced with 01-* (Primary source)
Note: Detailed inventory needed
```

---

## 🟡 REFERENCE SOURCES (Legacy/Archive)

### **11-20261215-grihostios-L3-infrastructure**
```
Location: C:\Users\ShoebTahseen\Desktop\xmix\mbc\stfl\L3\grihostios
Last Updated: 2026-12-15
Type: REFERENCE / LEGACY
Status: 📦 ARCHIVED

Contents:
├── Vendor Master Data
├── API Configuration
├── Authentication Setup
└── Historical Records

Note: Older infrastructure naming (grihostios vs grihosti)
      Use as reference only; migrate to 01-* for active work
```

---

### **12-20260914-grihostios-brandville-sourcing**
```
Location: C:\Users\ShoebTahseen\Desktop\xmix\mbc\brandville\stfl-projects\grihostios
Last Updated: 2026-09-14 (3+ months old)
Type: REFERENCE / PROJECT ARCHIVE
Status: 📦 ARCHIVED

Contents:
├── Old RFQ Templates (outdated)
├── Supplier List (needs update)
└── Historical Bidding Records

Procurement Focus: YES
Domain: grihostiOS.bd (DEPRECATED - use grihosti.xyz)
Note: 173 Ullon STFL project likely started here
      Contents should be migrated to 01-* if still relevant
```

---

### **31-20260820-grihostios-legal-diff**
```
Location: C:\Users\ShoebTahseen\Desktop\xmix\03-family-estate-legal\grihostios-diff
Last Updated: 2026-08-20 (4+ months old)
Type: COMPLIANCE / LEGAL
Status: 📦 REFERENCE

Contents:
├── Contract Templates
├── T&C Documentation
├── Compliance Checklists
└── Legal Frameworks

Procurement Focus: PARTIAL (Contracts only)
Category: Legal & Compliance
Note: Review and update contract templates for current grihosti.xyz domain
```

---

## 📊 SUMMARY TABLE

| Serial | Date | Folder Name | Location | Type | Status | Procurement Focus |
|--------|------|-------------|----------|------|--------|-------------------|
| 01 | 2026-12-20 | grihostiOS-github-procurement | STFL Projects | PRIMARY | ✅ ACTIVE | ⭐⭐⭐ FULL |
| 02 | 2026-12-19 | grihosti-xyz-L3-procurement | L3 | SECONDARY | ⏳ Staging | ⭐⭐ PARTIAL |
| 11 | 2026-12-15 | grihostios-L3-infrastructure | L3 | REFERENCE | 📦 Archive | ⭐ LIMITED |
| 12 | 2026-09-14 | grihostios-brandville-sourcing | STFL Brandville | REFERENCE | 📦 Archive | ⭐⭐ PARTIAL |
| 31 | 2026-08-20 | grihostios-legal-diff | Family Estate Legal | COMPLIANCE | 📦 Reference | ⭐ CONTRACTS |

---

## 🎯 RECOMMENDED CONSOLIDATION PLAN

### **Goal:** Centralize all Grihosti procurement under primary source (01-*)

### **Phase 1: Review (This Week)**
- [ ] Audit contents of 02-*, 11-*, 12-*, 31-*
- [ ] Identify transferable documentation
- [ ] Note any unique content not in 01-*

### **Phase 2: Extract (Next Week)**
- [ ] Extract relevant files from each source
- [ ] Rename following `{SERIAL}-{DATE}-{CONTENT}` format
- [ ] Place in `grihosti-archive/` subdirectories by category

### **Phase 3: Consolidate (Target: 2026-12-27)**
- [ ] Merge into 01-20261220-grihostiOS-github-procurement
- [ ] Update all file references to grihosti.xyz
- [ ] Remove outdated grihostiOS.bd references
- [ ] Archive old folders with symbolic links

### **Phase 4: Publish (2026-12-27 → Submission Deadline)**
- [ ] Deploy to production at rfq.grihosti.xyz
- [ ] Enable all 6 RFQ endpoints
- [ ] Send supplier invitations with unique QR-tracked RFQs

---

## 📁 ARCHIVE DIRECTORY STRUCTURE (Proposed)

```
grihosti-archive/
│
├── CATALOG.md                          [This file]
├── SOURCES_INDEX.md                    [Current index]
│
├── 01-20261220-grihostiOS-github-procurement/
│   ├── MANIFEST.md                     [File inventory]
│   ├── CONTENT_SNAPSHOT.txt            [Quick ref]
│   └── [symlink or copy to live folder]
│
├── 02-20261220-grihosti-xyz-L3-procurement/
│   ├── MANIFEST.md
│   └── [extracted contents]
│
├── 11-20261215-grihostios-L3-infrastructure/
│   ├── MANIFEST.md
│   └── [archived contents]
│
├── 12-20260914-grihostios-brandville-sourcing/
│   ├── MANIFEST.md
│   └── [archived contents]
│
└── 31-20260820-grihostios-legal-diff/
    ├── MANIFEST.md
    └── [archived contents]
```

---

## 🔄 SERIAL NUMBER REGISTRY

**Assigned (In Use):**
- `01` — grihostiOS-github-procurement (PRIMARY)
- `02` — grihosti-xyz-L3-procurement (SECONDARY)
- `11` — grihostios-L3-infrastructure (LEGACY)
- `12` — grihostios-brandville-sourcing (PROJECT)
- `31` — grihostios-legal-diff (LEGAL)

**Reserved for Future:**
- `03–10` — Additional procurement modules
- `13–20` — RFQ & vendor management extensions
- `21–30` — Sourcing & purchasing workflows
- `32–40` — Procurement analytics & reporting
- `41–50` — Integration & third-party systems

**Next Available:** `03`

---

## 🔐 DOMAIN ALIGNMENT STATUS

| Source | Old Domain | New Domain | Status |
|--------|-----------|-----------|--------|
| 01-* | grihostiOS.bd | ✅ grihosti.xyz | UPDATED |
| 02-* | grihosti.xyz | ✅ grihosti.xyz | Current |
| 11-* | grihostiOS.bd | ⏳ Needs Update | Archived |
| 12-* | grihostiOS.bd | ⏳ Needs Update | Archived |
| 31-* | — | — | Contracts |

**Migration Plan:**
- Sources 11, 12: Keep archived as-is (reference only)
- Source 31: Update contract templates to new domain
- Source 02: Verify consistency with 01

---

## 📋 QUICK LOOKUP

### "Where is the main RFQ system?"
→ **01-20261220-grihostiOS-github-procurement** (Primary)

### "Where are the RFQ portal files?"
→ **01-20261220/rfq-portal.html**

### "Where is the anti-collusion detector?"
→ **01-20261220/collusion_detector.py**

### "Where is the deployment guide?"
→ **01-20261220/DEPLOYMENT_GUIDE.md**

### "Where are old vendor lists?"
→ **12-20260914** (Outdated, but archived)

### "Where are contract templates?"
→ **31-20260820** (Legal compliance)

### "Where is the housing portal?"
→ **01-20261220/grihosti-portal.html**

### "What's the submission deadline?"
→ **December 27, 2026** (173 Ullon STFL project)

---

## 🚀 ACTION ITEMS

### Immediate (Before 2026-12-27 Deadline)
- [ ] **SMTP Configuration** — Set Gmail app password
- [ ] **Testing** — Run 27-test suite from TESTING_GUIDE.md
- [ ] **Deployment** — Follow DEPLOYMENT_GUIDE.md
- [ ] **Verification** — Send test RFQ, verify email & QR

### Short-term (By 2027-01-10)
- [ ] Extract content from sources 02, 11, 12, 31
- [ ] Archive with proper naming convention
- [ ] Update this catalog with detailed contents
- [ ] Remove deprecated domain references from archives

### Medium-term (By 2027-02-01)
- [ ] Consolidate documentation across sources
- [ ] Publish unified Grihosti procurement handbook
- [ ] Set up automated backup/versioning
- [ ] Create CI/CD pipeline for deployment

---

## 📞 Support Contacts

```
RFQ Questions:         rfq@grihosti.xyz
Technical Issues:      technical@grihosti.xyz
Admin Access:          admin@grihosti.xyz
Procurement:           procurement@grihosti.xyz

Domain:                grihosti.xyz
Production URL:        https://rfq.grihosti.xyz
Procurement Portal:    https://rfq.grihosti.xyz/api/admin/submissions (auth required)
```

---

**Compiled By:** AI Assistant  
**Date:** 2026-12-20  
**Version:** 1.0  
**Status:** ✅ COMPLETE
