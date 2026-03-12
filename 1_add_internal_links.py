#!/usr/bin/env python3
"""
Safe Internal Linking Generator
Adds "Related Pages" sections to connect your content
"""
import os
import re
import shutil
from pathlib import Path
from datetime import datetime

def backup_files(directory):
    backup_dir = directory / f"BACKUP_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    backup_dir.mkdir(exist_ok=True)
    for f in directory.glob("*.html"):
        shutil.copy2(f, backup_dir / f.name)
    print(f"✅ Backed up to: {backup_dir}")
    return backup_dir

def add_related_links(file_path, links):
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    if 'Related Pages' in content:
        return False
    
    links_html = '''
<!-- Related Pages -->
<section style="background: #f8f9fa; padding: 40px 0; margin-top: 40px;">
    <div class="container">
        <h3 style="color: #0A5C66; margin-bottom: 20px;">Related Pages</h3>
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 15px;">
'''
    for url, text in links:
        links_html += f'            <a href="{url}" style="background: white; padding: 15px; border-radius: 8px; text-decoration: none; color: #0A5C66; border: 2px solid #e9ecef; display: block;">{text} →</a>\n'
    
    links_html += '''        </div>
    </div>
</section>
'''
    
    if '<footer' in content.lower():
        content = re.sub(r'(<footer)', links_html + r'\n\1', content, flags=re.IGNORECASE)
    else:
        content = content.replace('</body>', links_html + '\n</body>')
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    return True

def main():
    directory = Path(input("Enter website folder path: ").strip() or ".")
    if not directory.exists():
        print("❌ Directory not found")
        return
    
    backup_files(directory)
    
    # Define links for key pages
    page_links = {
        'index.html': [
            ('about-sv-heart-care-rajahmundry.html', 'About Our Hospital'),
            ('doctor.html', 'Meet Dr. AV Subbarao'),
            ('services.html', 'Our Cardiac Services'),
            ('contact.html', 'Book Appointment')
        ],
        'doctor.html': [
            ('about-sv-heart-care-rajahmundry.html', 'About Hospital'),
            ('angiogram-second-opinion.html', 'Second Opinion'),
            ('contact.html', 'Book Consultation')
        ],
        'services.html': [
            ('angiogram.html', 'Angiography'),
            ('2d-echo-cost-rajahmundry.html', '2D Echo Test'),
            ('tmt-treadmill-test-price.html', 'TMT Test'),
            ('chest-pain-heart-attack-treatment.html', 'Emergency Care')
        ],
        'angiogram.html': [
            ('angiogram-second-opinion.html', 'Need Second Opinion?'),
            ('chest-pain-heart-attack-treatment.html', 'Emergency Treatment'),
            ('contact.html', 'Schedule Procedure')
        ],
        '2d-echo-cost-rajahmundry.html': [
            ('tmt-treadmill-test-price.html', 'TMT Test'),
            ('ecg-holter-monitoring.html', 'ECG Services'),
            ('services.html', 'All Services')
        ],
        'contact.html': [
            ('doctor.html', 'About Doctor'),
            ('emergency-protocol.html', 'Emergency Info'),
            ('services.html', 'Our Services')
        ]
    }
    
    for page, links in page_links.items():
        page_path = directory / page
        if page_path.exists():
            if add_related_links(page_path, links):
                print(f"✅ Added links to {page}")
            else:
                print(f"ℹ️  Skipped {page} (already has links or not found)")
    
    print("\n✅ Internal linking complete!")

if __name__ == "__main__":
    main()