#!/usr/bin/env python3
"""
Adds consistent header/navigation and footer to all pages
Preserves existing content
"""
import os
import re
import shutil
from pathlib import Path
from datetime import datetime

HEADER_HTML = '''
<!-- Universal Header -->
<div class="top-bar" style="background: #0A5C66; color: white; padding: 10px 0; font-size: 14px;">
    <div class="container" style="max-width: 1280px; margin: 0 auto; padding: 0 24px; display: flex; justify-content: space-between;">
        <div>🚨 24/7 EMERGENCY: <strong>+91-883-000-0000</strong></div>
        <div><a href="emergency-protocol.html" style="color: white; text-decoration: underline;">Emergency Protocol →</a></div>
    </div>
</div>
<header style="background: rgba(255,255,255,0.95); position: sticky; top: 0; z-index: 1000; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
    <div class="container" style="max-width: 1280px; margin: 0 auto; padding: 18px 24px; display: flex; justify-content: space-between; align-items: center;">
        <a href="index.html" style="font-size: 26px; font-weight: 800; color: #0A5C66; text-decoration: none;">
            <span style="color: #D90429;">❤️ SV</span> Heart Care
        </a>
        <nav style="display: flex; gap: 30px; align-items: center;">
            <a href="index.html" style="color: #2B3A42; text-decoration: none; font-weight: 600;">Home</a>
            <a href="about-sv-heart-care-rajahmundry.html" style="color: #2B3A42; text-decoration: none; font-weight: 600;">About</a>
            <a href="services.html" style="color: #2B3A42; text-decoration: none; font-weight: 600;">Services</a>
            <a href="doctor.html" style="color: #2B3A42; text-decoration: none; font-weight: 600;">Doctor</a>
            <a href="contact.html" style="color: #2B3A42; text-decoration: none; font-weight: 600;">Contact</a>
            <a href="tel:+918830000000" style="border: 2px solid #0A5C66; color: #0A5C66; padding: 10px 20px; border-radius: 8px; text-decoration: none; font-weight: 600;">📞 Call</a>
        </nav>
    </div>
</header>
<!-- End Header -->
'''

FOOTER_HTML = '''
<!-- Universal Footer -->
<footer style="background: #2B3A42; color: white; padding: 60px 0 30px; margin-top: 50px;">
    <div class="container" style="max-width: 1280px; margin: 0 auto; padding: 0 24px;">
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 40px; margin-bottom: 40px;">
            <div>
                <h3 style="color: #C89B3C; margin-bottom: 20px;">SV Heart Care</h3>
                <p style="color: #CBD5E1; margin-bottom: 15px;">Rajahmundry's trusted cardiac care center led by Dr. AV Subbarao.</p>
                <p><strong>Emergency:</strong> +91-883-000-0000</p>
            </div>
            <div>
                <h3 style="margin-bottom: 20px;">Quick Links</h3>
                <ul style="list-style: none; padding: 0;">
                    <li style="margin-bottom: 10px;"><a href="about-sv-heart-care-rajahmundry.html" style="color: #CBD5E1; text-decoration: none;">About Us</a></li>
                    <li style="margin-bottom: 10px;"><a href="services.html" style="color: #CBD5E1; text-decoration: none;">Services</a></li>
                    <li style="margin-bottom: 10px;"><a href="doctor.html" style="color: #CBD5E1; text-decoration: none;">Dr. Subbarao</a></li>
                    <li style="margin-bottom: 10px;"><a href="contact.html" style="color: #CBD5E1; text-decoration: none;">Contact</a></li>
                </ul>
            </div>
            <div>
                <h3 style="margin-bottom: 20px;">Location</h3>
                <p style="color: #CBD5E1; line-height: 1.6;">
                    78-10-9, Syamala Nagar,<br>
                    Behind RTC Complex,<br>
                    Rajahmundry - 533103
                </p>
            </div>
        </div>
        <div style="border-top: 1px solid rgba(255,255,255,0.1); padding-top: 25px; text-align: center; color: #94A3B8; font-size: 14px;">
            <p>© 2026 SV Heart Care Centre. All Rights Reserved.</p>
        </div>
    </div>
</footer>
<!-- End Footer -->
'''

def backup(directory):
    backup_dir = directory / f"BACKUP_HEADER_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    backup_dir.mkdir(exist_ok=True)
    for f in directory.glob("*.html"):
        shutil.copy2(f, backup_dir / f.name)
    print(f"✅ Backup created: {backup_dir}")

def add_universal_header_footer(file_path):
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    # Skip if already has universal header
    if 'Universal Header' in content:
        return False, "Already has universal header"
    
    # Add header after <body>
    if '<body>' in content:
        content = content.replace('<body>', '<body>\n' + HEADER_HTML)
    elif '<body' in content:
        # Handle <body class="...">
        content = re.sub(r'(<body[^>]*>)', r'\1\n' + HEADER_HTML, content)
    
    # Add footer before </body>
    if '</body>' in content:
        content = content.replace('</body>', FOOTER_HTML + '\n</body>')
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return True, "Added header and footer"

def main():
    directory = Path(input("Enter website folder path: ").strip() or ".")
    if not directory.exists():
        print("❌ Directory not found")
        return
    
    backup(directory)
    
    for html_file in directory.glob("*.html"):
        if html_file.name == "index.html":
            continue  # Skip index as it already has good header
        
        success, msg = add_universal_header_footer(html_file)
        if success:
            print(f"✅ {html_file.name}: {msg}")
        else:
            print(f"ℹ️  {html_file.name}: {msg}")
    
    print("\n✅ Header/Footer addition complete!")

if __name__ == "__main__":
    main()