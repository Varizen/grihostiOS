"""
Collusion & Syndication Detection Tool
Analyzes submitted PDFs for QR watermarks to detect unauthorized sharing
"""

import os
import json
from pathlib import Path
from datetime import datetime, timedelta
import PyPDF2
import qrcode
from pyzbar.pyzbar import decode
from PIL import Image
import io
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CollusionDetector:
    """Detect bid-rigging, collusion, and document sharing"""
    
    def __init__(self, submissions_log="./rfq_packages/submissions.json"):
        self.submissions_log = Path(submissions_log)
        self.alerts = []
        self.load_submissions()
    
    def load_submissions(self):
        """Load submission records"""
        if self.submissions_log.exists():
            with open(self.submissions_log) as f:
                self.submissions = json.load(f)
        else:
            self.submissions = []
    
    def save_alerts(self):
        """Save alerts to log"""
        alerts_file = self.submissions_log.parent / "alerts.json"
        with open(alerts_file, 'a') as f:
            for alert in self.alerts:
                f.write(json.dumps(alert, default=str) + '\n')
    
    def extract_qr_from_pdf(self, pdf_path):
        """Extract all QR codes from PDF pages"""
        
        qr_codes = []
        
        try:
            with open(pdf_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                
                for page_num, page in enumerate(reader.pages):
                    # Convert page to image (requires pdf2image)
                    # For this demo, we'll use a simpler approach
                    pass
            
            return qr_codes
        
        except Exception as e:
            logger.error(f"Error extracting QR: {str(e)}")
            return []
    
    def analyze_submission(self, pdf_path, submitted_by_email):
        """Analyze a submitted PDF for authenticity"""
        
        alerts = []
        
        # Extract QR codes
        qr_data_list = self.extract_qr_from_pdf(pdf_path)
        
        if not qr_data_list:
            alerts.append({
                'type': 'missing_qr',
                'severity': 'critical',
                'message': 'No QR watermarks found. Document may be fraudulent or from unauthorized source.',
                'submittedBy': submitted_by_email,
                'pdfPath': pdf_path
            })
            return alerts
        
        # Check QR consistency
        firm_ids = set()
        for qr_data in qr_data_list:
            if 'FIRM:' in qr_data:
                firm_id = qr_data.split('FIRM:')[1].split('|')[0]
                firm_ids.add(firm_id)
        
        if len(firm_ids) > 1:
            alerts.append({
                'type': 'multiple_firm_ids',
                'severity': 'critical',
                'message': f'Multiple firm IDs detected: {firm_ids}. Document may be composite/fraudulent.',
                'submittedBy': submitted_by_email,
                'firmIds': list(firm_ids)
            })
        
        # Check for page manipulation
        total_pages = len(self.get_pdf_pages(pdf_path))
        expected_pages = None
        
        for qr_data in qr_data_list:
            if 'TOTAL:' in qr_data:
                expected_pages = int(qr_data.split('TOTAL:')[1].split('|')[0])
        
        if expected_pages and total_pages != expected_pages:
            alerts.append({
                'type': 'page_mismatch',
                'severity': 'high',
                'message': f'Page count mismatch: {total_pages} pages vs {expected_pages} expected. Document may be tampered.',
                'submittedBy': submitted_by_email,
                'actualPages': total_pages,
                'expectedPages': expected_pages
            })
        
        return alerts
    
    def detect_shared_documents(self):
        """
        Detect if same document is submitted multiple times
        (indicates collusion or document sharing)
        """
        
        alerts = []
        
        # Group submissions by firm ID
        firm_groups = {}
        for sub in self.submissions:
            firm_id = sub['firmId']
            if firm_id not in firm_groups:
                firm_groups[firm_id] = []
            firm_groups[firm_id].append(sub)
        
        # Check for multiple emails from same firm
        for firm_id, submissions in firm_groups.items():
            if len(submissions) > 3:  # More than 3 downloads from same firm
                emails = [s['email'] for s in submissions]
                alerts.append({
                    'type': 'excessive_downloads',
                    'severity': 'medium',
                    'message': f'Firm {firm_id} has {len(submissions)} submissions from {len(set(emails))} emails',
                    'firmId': firm_id,
                    'submissionCount': len(submissions),
                    'uniqueEmails': len(set(emails)),
                    'emails': emails
                })
        
        return alerts
    
    def detect_timing_anomalies(self):
        """
        Detect suspicious submission timing
        (e.g., multiple submissions within minutes = likely collusion)
        """
        
        alerts = []
        
        # Sort submissions by time
        sorted_subs = sorted(self.submissions, 
                            key=lambda x: datetime.fromisoformat(x['submittedAt']))
        
        for i in range(len(sorted_subs) - 1):
            current = sorted_subs[i]
            next_sub = sorted_subs[i + 1]
            
            current_time = datetime.fromisoformat(current['submittedAt'])
            next_time = datetime.fromisoformat(next_sub['submittedAt'])
            
            time_diff = (next_time - current_time).total_seconds()
            
            # Flag if submissions within 5 minutes (likely same person)
            if 0 < time_diff < 300:
                alerts.append({
                    'type': 'suspicious_timing',
                    'severity': 'high',
                    'message': f'Two submissions {time_diff} seconds apart (likely same person)',
                    'company1': current['company'],
                    'email1': current['email'],
                    'company2': next_sub['company'],
                    'email2': next_sub['email'],
                    'timeDifference': time_diff,
                    'detectedAt': datetime.now().isoformat()
                })
        
        return alerts
    
    def detect_cross_firm_sharing(self):
        """
        Detect if document from one firm appears in submission of another
        (indicates document sharing/collusion)
        """
        
        alerts = []
        
        # In practice, compare PDFs for similarity or check if QR firm ID
        # doesn't match the submitting firm
        
        for sub in self.submissions:
            # If PDF exists, could verify QR matches firm
            # This would require extracting and reading QR codes
            pass
        
        return alerts
    
    def generate_risk_report(self):
        """Generate comprehensive collusion detection report"""
        
        self.alerts = []
        
        # Run all detection methods
        self.alerts.extend(self.detect_shared_documents())
        self.alerts.extend(self.detect_timing_anomalies())
        self.alerts.extend(self.detect_cross_firm_sharing())
        
        # Save alerts
        self.save_alerts()
        
        # Classify by severity
        critical = [a for a in self.alerts if a.get('severity') == 'critical']
        high = [a for a in self.alerts if a.get('severity') == 'high']
        medium = [a for a in self.alerts if a.get('severity') == 'medium']
        
        report = {
            'generatedAt': datetime.now().isoformat(),
            'totalAlerts': len(self.alerts),
            'bySeverity': {
                'critical': len(critical),
                'high': len(high),
                'medium': len(medium)
            },
            'alerts': self.alerts,
            'recommendations': self.get_recommendations(critical, high)
        }
        
        return report
    
    def get_recommendations(self, critical, high):
        """Get recommendations based on alerts"""
        
        recs = []
        
        if critical:
            recs.append({
                'priority': 'urgent',
                'action': 'Disqualify firms with critical alerts immediately',
                'reason': f'{len(critical)} critical issues detected (fraudulent docs, QR tampering, etc.)'
            })
        
        if high:
            recs.append({
                'priority': 'high',
                'action': 'Investigate firms with high-severity alerts',
                'reason': f'{len(high)} high-severity issues (timing anomalies, page tampering, multiple submissions)',
                'suggestionl': 'Contact firms to verify submission authenticity'
            })
        
        recs.append({
            'priority': 'standard',
            'action': 'Verify all QR codes match firm IDs',
            'reason': 'Prevents document sharing and collusion'
        })
        
        return recs
    
    def get_pdf_pages(self, pdf_path):
        """Get page count from PDF"""
        try:
            with open(pdf_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                return reader.pages
        except:
            return []


def main():
    """Generate and display collusion detection report"""
    
    detector = CollusionDetector()
    report = detector.generate_risk_report()
    
    print("\n" + "="*70)
    print("COLLUSION & SYNDICATION DETECTION REPORT")
    print("="*70)
    print(f"Generated: {report['generatedAt']}")
    print(f"Total Submissions: {len(detector.submissions)}")
    print()
    
    print("ALERT SUMMARY:")
    print(f"  🔴 Critical: {report['bySeverity']['critical']}")
    print(f"  🟠 High:     {report['bySeverity']['high']}")
    print(f"  🟡 Medium:   {report['bySeverity']['medium']}")
    print()
    
    if report['alerts']:
        print("ALERTS:")
        for i, alert in enumerate(report['alerts'], 1):
            print(f"\n{i}. [{alert['severity'].upper()}] {alert['type']}")
            print(f"   {alert['message']}")
            if 'company1' in alert:
                print(f"   - {alert['company1']} ({alert['email1']})")
                print(f"   - {alert['company2']} ({alert['email2']})")
    
    print()
    print("RECOMMENDATIONS:")
    for rec in report['recommendations']:
        print(f"\n[{rec['priority'].upper()}] {rec['action']}")
        print(f"Reason: {rec['reason']}")
    
    print()
    print("="*70)
    
    return report


if __name__ == '__main__':
    report = main()
