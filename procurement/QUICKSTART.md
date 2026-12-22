# RFQ System — Quick Start (5 Minutes)
**Get the system running in 5 minutes**

---

## ⚡ 1-Minute Setup (Without Email)

### Step 1: Install Python packages
```bash
cd procurement
pip install -r requirements.txt
```

### Step 2: Start the backend
```bash
python rfq_backend.py
```

You should see:
```
 * Running on http://127.0.0.1:5000
 * Press CTRL+C to quit
```

### Step 3: Open the portal
```bash
# In browser, navigate to:
file:///C:/Users/ShoebTahseen/Desktop/xmix/mbc/stfl/projects/grihostiOS-github/procurement/rfq-portal.html

# Or open a simple local server:
python -m http.server 8000
# Then visit: http://localhost:8000/rfq-portal.html
```

You should see the **clean white RFQ portal form**.

---

## 🚀 5-Minute Setup (With Email)

### Step 1: Create .env file

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

### Step 2: Configure Gmail

1. Go to: https://myaccount.google.com/apppasswords
2. Select "Mail" and "Windows"
3. Generate and copy the app password
4. Edit `.env`:
   ```env
   SMTP_EMAIL=your-gmail@gmail.com
   SMTP_PASSWORD=xxxx xxxx xxxx xxxx
   SMTP_SERVER=smtp.gmail.com
   SMTP_PORT=587
   ADMIN_TOKEN=your-secret-token-here
   ```

### Step 3: Restart backend

```bash
python rfq_backend.py
```

### Step 4: Test the system

**In another terminal:**

```bash
# Test RFQ generation
curl -X POST http://localhost:5000/api/rfq/generate \
  -H "Content-Type: application/json" \
  -d '{
    "company": "Test Company",
    "contact": "Test User",
    "email": "your-email@gmail.com",
    "phone": "+8801712345678",
    "role": "director"
  }'
```

**You should receive an email within 2 minutes** with a download link.

✅ **System is ready!**

---

## 📋 What to Do Next

### View Generated Files

```bash
ls -la rfq_packages/
# You should see:
# FIRM-A1B2C3D4E5F6/
#   └─ rfq.pdf
# submissions.json
```

### View Submissions

```bash
# Display JSON submissions (formatted)
python -m json.tool rfq_packages/submissions.json

# Should show:
# [
#   {
#     "firmId": "FIRM-A1B2C3D4E5F6",
#     "company": "Test Company",
#     "email": "your-email@gmail.com",
#     "status": "generated"
#   }
# ]
```

### View Admin Dashboard

```bash
ADMIN_TOKEN="your-secret-token-here"

curl -H "Authorization: Bearer $ADMIN_TOKEN" \
  http://localhost:5000/api/admin/submissions | python -m json.tool
```

### Download Test RFQ

Extract token from email and download:

```bash
# Replace TOKEN with actual token from email
TOKEN="your-token-from-email"

curl "http://localhost:5000/api/rfq/download?token=$TOKEN" \
  -o test_rfq.pdf

# Verify PDF
file test_rfq.pdf
# Should show: "PDF document, version 1.4"
```

### Analyze Downloaded PDF

```bash
# Check for QR codes
python collusion_detector.py
```

---

## 🧪 Quick Test Cases

### Test 1: Form Validation

**In browser portal:**

1. Try submitting empty form
   - ✅ Form should not submit
2. Enter invalid email
   - ✅ Error message appears
3. Uncheck acknowledgments
   - ✅ Submit button disabled
4. Fill all fields correctly
   - ✅ Form submits, modal shows Firm ID

### Test 2: Rate Limiting

```bash
# Submit twice from same email within 1 minute

# First submission (succeeds)
curl -X POST http://localhost:5000/api/rfq/generate \
  -H "Content-Type: application/json" \
  -d '{
    "company": "Company 1",
    "contact": "User 1",
    "email": "test@example.com",
    "phone": "+8801712345678",
    "role": "director"
  }'

# Second submission (should fail with rate limit error)
curl -X POST http://localhost:5000/api/rfq/generate \
  -H "Content-Type: application/json" \
  -d '{
    "company": "Company 2",
    "contact": "User 2",
    "email": "test@example.com",
    "phone": "+8801787654321",
    "role": "manager"
  }'

# Expected: "Please wait 1 hour before requesting another RFQ"
```

### Test 3: QR Code Verification

```bash
# After downloading PDF, verify QR codes
python3 << 'EOF'
from PyPDF2 import PdfReader

pdf_path = "test_rfq.pdf"
with open(pdf_path, 'rb') as f:
    reader = PdfReader(f)
    print(f"✅ PDF has {len(reader.pages)} pages")
    print("✅ Each page should contain QR code (bottom-right)")
EOF
```

---

## 🐛 Troubleshooting

### "Connection refused" on localhost:5000

```bash
# Check if Flask is running
# Kill any existing processes
pkill -f rfq_backend

# Restart
python rfq_backend.py
```

### Emails not sending

```bash
# Test SMTP connection
python3 << 'EOF'
import smtplib
import os
from dotenv import load_dotenv

load_dotenv()

try:
    server = smtplib.SMTP(os.getenv('SMTP_SERVER'), int(os.getenv('SMTP_PORT')))
    server.starttls()
    server.login(os.getenv('SMTP_EMAIL'), os.getenv('SMTP_PASSWORD'))
    print("✅ SMTP connection successful!")
    server.quit()
except Exception as e:
    print(f"❌ SMTP Error: {e}")
    print("Check your .env file:")
    print(f"  SMTP_EMAIL: {os.getenv('SMTP_EMAIL')}")
    print(f"  SMTP_SERVER: {os.getenv('SMTP_SERVER')}")
    print(f"  SMTP_PORT: {os.getenv('SMTP_PORT')}")
EOF
```

### "Port 5000 already in use"

```bash
# Find process using port 5000
lsof -i :5000

# Kill the process
kill -9 <PID>

# Then restart Flask
python rfq_backend.py
```

### PDF not downloading

```bash
# Check if PDF was created
ls -lh rfq_packages/FIRM-*/rfq.pdf

# If not found, check Flask logs for errors
# (Look at terminal where Flask is running)

# Check submission record
python -m json.tool rfq_packages/submissions.json | grep "downloadedAt"
```

---

## 📊 Key Files

| File | Purpose | Status |
|------|---------|--------|
| `rfq-portal.html` | Frontend portal | ✅ Ready |
| `rfq_backend.py` | API server | ✅ Ready |
| `rfq_generator.py` | PDF generation | ✅ Ready |
| `collusion_detector.py` | Anti-collusion analysis | ✅ Ready |
| `requirements.txt` | Python dependencies | ✅ Ready |
| `.env.example` | Environment template | ✅ Ready |
| `RFQ_SYSTEM_README.md` | Full documentation | ✅ Ready |
| `DEPLOYMENT_GUIDE.md` | Production setup | ✅ Ready |
| `TESTING_GUIDE.md` | QA procedures | ✅ Ready |
| `SYSTEM_ARCHITECTURE.md` | Technical design | ✅ Ready |

---

## 🎯 Next Steps

### For Testing
1. ✅ Start backend (`python rfq_backend.py`)
2. ✅ Open portal in browser
3. ✅ Submit test form
4. ✅ Check email for download link
5. ✅ Download PDF and verify QR codes
6. See `TESTING_GUIDE.md` for comprehensive test suite

### For Production
1. Configure `.env` with real SMTP credentials
2. Run test suite from `TESTING_GUIDE.md`
3. Follow `DEPLOYMENT_GUIDE.md` for server setup
4. Enable SSL/HTTPS
5. Set up monitoring and backups
6. Launch at `https://rfq.grihosti.xyz`

---

## 📞 Support

**For questions:**
- Technical: `technical@grihosti.xyz`
- Admin: `admin@grihosti.xyz`
- RFQ Issues: `rfq@grihosti.xyz`

**Documentation:**
- Full System: `RFQ_SYSTEM_README.md`
- Deployment: `DEPLOYMENT_GUIDE.md`
- Testing: `TESTING_GUIDE.md`
- Architecture: `SYSTEM_ARCHITECTURE.md`

---

**Status:** ✅ **READY TO RUN**

**Command to start immediately:**
```bash
cd procurement && python rfq_backend.py
```

Then open: `rfq-portal.html` in browser

**You're all set!** 🚀
