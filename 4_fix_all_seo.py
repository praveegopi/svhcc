#!/usr/bin/env python3
"""
Master SEO Fixer - Adds all missing SEO elements safely
"""
import os
import re
import json
import shutil
from pathlib import Path
from datetime import datetime

def backup(directory):
    backup_dir = directory / f"BACKUP_SEO_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    backup_dir.mkdir(exist_ok=True)
    for f in directory.glob("*.html"):
        shutil.copy2(f, backup_dir / f.name)
    print(f"✅ Backup created: {backup_dir}")
    return backup_dir

def get_page_info(content):
    title = re.search(r'<title[^>]*>(.*?)</title>', content, re.I|re.S)
    desc = re.search(r'<meta[^>]*name=["\']description["\'][^>]*content=["\']([^"\']+)["\']', content, re.I)
    return {
        'title': title.group(1).strip() if title else 'SV Heart Care Centre',
        'description': desc.group(1) if desc else 'Best cardiac hospital in Rajahmundry'
    }

def generate_schema(page_name, info):
    schemas = [{
        "@context": "https://schema.org",
        "@type": "MedicalClinic",
        "name": "SV Heart Care Centre",
        "url": f"https://www.svheartcare.com/{page_name}",
        "telephone": "+91-883-000-0000",
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "78-10-9, Syamala Nagar, Behind RTC Complex",
            "addressLocality": "Rajahmundry",
            "addressRegion": "Andhra Pradesh",
            "postalCode": "533103"
        }
    }]
    
    if 'doctor' in page_name.lower():
        schemas.append({
            "@type": "Physician",
            "name": "Dr. Ankala V. Subbarao",
            "medicalSpecialty": "Cardiology"
        })
    
    return json.dumps(schemas, indent=2)

def fix_page(file_path):
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    original = content
    changes = []
    page_name = file_path.name
    info = get_page_info(content)
    url = f"https://www.svheartcare.com/{page_name}"
    
    # 1. Viewport
    if '<meta name="viewport"' not in content.lower():
        viewport = '<meta name="viewport" content="width=device-width, initial-scale=1.0">'
        content = content.replace('<head>', f'<head>\n    {viewport}')
        changes.append("Added viewport")
    
    # 2. Charset
    if '<meta charset' not in content.lower():
        charset = '<meta charset="UTF-8">'
        content = content.replace('<head>', f'<head>\n    {charset}')
        changes.append("Added charset")
    
    # 3. Canonical
    if '<link rel="canonical"' not in content.lower():
        canonical = f'<link rel="canonical" href="{url}" />'
        content = content.replace('</head>', f'    {canonical}\n</head>')
        changes.append("Added canonical")
    
    # 4. Open Graph
    if 'property="og:title"' not in content.lower():
        og = f'''<meta property="og:title" content="{info['title']}" />
<meta property="og:description" content="{info['description']}" />
<meta property="og:type" content="website" />
<meta property="og:url" content="{url}" />'''
        content = content.replace('</head>', f'    {og}\n</head>')
        changes.append("Added Open Graph")
    
    # 5. Twitter Cards
    if 'name="twitter:card"' not in content.lower():
        twitter = f'''<meta name="twitter:card" content="summary_large_image" />
<meta name="twitter:title" content="{info['title']}" />
<meta name="twitter:description" content="{info['description']}" />'''
        content = content.replace('</head>', f'    {twitter}\n</head>')
        changes.append("Added Twitter Cards")
    
    # 6. Favicon
    if 'rel="icon"' not in content.lower():
        favicon = '<link rel="icon" type="image/x-icon" href="/favicon.ico" />'
        content = content.replace('</head>', f'    {favicon}\n</head>')
        changes.append("Added favicon")
    
    # 7. Schema
    if 'application/ld+json' not in content:
        schema = generate_schema(page_name, info)
        script = f'<script type="application/ld+json">\n{schema}\n</script>'
        content = content.replace('</head>', f'    {script}\n</head>')
        changes.append("Added Schema markup")
    
    # 8. Lazy loading images
    imgs = re.findall(r'<img[^>]*>', content, re.I)
    lazy_count = 0
    for img in imgs:
        if 'loading=' not in img.lower():
            new_img = img.replace('<img', '<img loading="lazy"')
            content = content.replace(img, new_img)
            lazy_count += 1
    if lazy_count > 0:
        changes.append(f"Lazy loading on {lazy_count} images")
    
    # 9. Fix broken links
    broken_map = {
        'book-appointment.html': 'contact.html',
        'appointment.html': 'contact.html',
        'second-opinion.html': 'angiogram-second-opinion.html',
        'heart-attack.html': 'chest-pain-heart-attack-treatment.html',
        'diagnostics.html': 'services.html',
        'heart-surgery-second-opinion-rajahmundry.html': 'angiogram-second-opinion.html'
    }
    fixed = 0
    for old, new in broken_map.items():
        if old in content:
            content = content.replace(f'href="{old}"', f'href="{new}"')
            fixed += 1
    if fixed > 0:
        changes.append(f"Fixed {fixed} broken links")
    
    # 10. Ensure H1 exists
    if '<h1' not in content.lower():
        h1 = f'<h1 style="position:absolute;left:-9999px;">{info["title"]}</h1>'
        content = content.replace('<body>', f'<body>\n{h1}')
        changes.append("Added hidden H1")
    
    if changes and content != original:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return True, changes
    return False, []

def main():
    directory = Path(input("Enter website folder path: ").strip() or ".")
    if not directory.exists():
        print("❌ Directory not found")
        return
    
    backup(directory)
    
    total_fixed = 0
    for html_file in directory.glob("*.html"):
        fixed, changes = fix_page(html_file)
        if fixed:
            print(f"✅ {html_file.name}:")
            for c in changes:
                print(f"   • {c}")
            total_fixed += 1
        else:
            print(f"ℹ️  {html_file.name}: No changes needed")
    
    print(f"\n✅ SEO optimization complete! Fixed {total_fixed} pages.")

if __name__ == "__main__":
    main()