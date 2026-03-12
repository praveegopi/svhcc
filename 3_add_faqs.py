#!/usr/bin/env python3
"""
Adds FAQ sections to pages for voice search SEO
"""
import os
import re
import shutil
from pathlib import Path
from datetime import datetime

FAQS = {
    'contact.html': [
        ("How do I book an appointment with Dr. AV Subbarao?", 
         "You can book by calling our 24/7 helpline at +91-883-000-0000 or visiting our hospital directly behind RTC Complex in Rajahmundry."),
        ("What are the visiting hours?", 
         "Our emergency services are available 24/7. For regular consultations, call to confirm Dr. Subbarao's availability."),
        ("Is parking available?", 
         "Yes, we provide parking facilities for patients at our Syamala Nagar location.")
    ],
    'doctor.html': [
        ("What is Dr. Subbarao's experience?", 
         "Dr. Ankala V. Subbarao is a PGIMER Gold Medalist with over 25 years of experience in interventional cardiology."),
        ("What are the specializations?", 
         "He specializes in angioplasty, angiography, and emergency cardiac care with 2,500+ successful procedures."),
        ("Can I get a second opinion?", 
         "Yes, Dr. Subbarao provides honest second opinions on angiogram reports and treatment recommendations.")
    ],
    'angiogram.html': [
        ("What is the cost of angiogram in Rajahmundry?", 
         "We offer affordable angiogram services with transparent pricing. Contact us at +91-883-000-0000 for current rates."),
        ("Is angiogram painful?", 
         "No, it's performed under local anesthesia. You may feel slight pressure but it's generally well-tolerated."),
        ("How long does it take?", 
         "The procedure takes 30-60 minutes, with a few hours of observation afterward.")
    ],
    '2d-echo-cost-rajahmundry.html': [
        ("What is the 2D Echo cost?", 
         "We offer competitive pricing for 2D Echo with Color Doppler. Call +91-883-000-0000 for current rates."),
        ("How to prepare for 2D Echo?", 
         "No special preparation needed. Wear comfortable clothing and avoid lotion on chest area."),
        ("Is 2D Echo safe?", 
         "Yes, it's completely safe and non-invasive using ultrasound waves without radiation.")
    ],
    'emergency-protocol.html': [
        ("What to do if I suspect a heart attack?", 
         "Call +91-883-000-0000 immediately. Do not drive yourself. Chew aspirin if available."),
        ("Is Cath Lab available 24/7?", 
         "Yes, our advanced Cath Lab is operational 24/7 with Dr. Subbarao ready for emergency procedures."),
        ("What are heart attack symptoms?", 
         "Chest pain/pressure, pain radiating to arm/jaw, shortness of breath, sweating, and nausea.")
    ]
}

def backup(directory):
    backup_dir = directory / f"BACKUP_FAQ_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    backup_dir.mkdir(exist_ok=True)
    for f in directory.glob("*.html"):
        shutil.copy2(f, backup_dir / f.name)
    print(f"✅ Backup created: {backup_dir}")

def add_faqs(file_path, faqs):
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    if '🎙️' in content or 'Frequently Asked' in content:
        return False, "Already has FAQs"
    
    faq_html = '''
<!-- Voice Search FAQs -->
<section style="background: #f4f7f9; padding: 60px 0; margin-top: 40px;">
    <div class="container" style="max-width: 900px; margin: 0 auto; padding: 0 24px;">
        <h2 style="text-align: center; color: #0A5C66; margin-bottom: 40px; font-size: 2rem;">Frequently Asked Questions</h2>
'''
    
    for q, a in faqs:
        faq_html += f'''
        <div style="background: white; padding: 25px; margin-bottom: 20px; border-radius: 8px; border-left: 4px solid #0A5C66; box-shadow: 0 2px 4px rgba(0,0,0,0.05);">
            <h3 style="color: #0A5C66; font-size: 1.2rem; margin-bottom: 12px;">🎙️ "{q}"</h3>
            <p style="color: #64748B; line-height: 1.7; margin: 0;">{a}</p>
        </div>
'''
    
    faq_html += '''    </div>
</section>
<!-- End FAQs -->
'''
    
    # Insert before footer
    if '<footer' in content.lower():
        content = re.sub(r'(<footer)', faq_html + r'\n\1', content, flags=re.IGNORECASE)
    else:
        content = content.replace('</body>', faq_html + '\n</body>')
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return True, f"Added {len(faqs)} FAQs"

def main():
    directory = Path(input("Enter website folder path: ").strip() or ".")
    if not directory.exists():
        print("❌ Directory not found")
        return
    
    backup(directory)
    
    for page, faqs in FAQS.items():
        page_path = directory / page
        if page_path.exists():
            success, msg = add_faqs(page_path, faqs)
            if success:
                print(f"✅ {page}: {msg}")
            else:
                print(f"ℹ️  {page}: {msg}")
        else:
            print(f"⚠️  {page}: File not found")
    
    print("\n✅ FAQ addition complete!")

if __name__ == "__main__":
    main()