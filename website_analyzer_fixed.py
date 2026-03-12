#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SV Heart Care Website SEO & Structure Analyzer
Analyzes all HTML files and generates comprehensive report
"""

import os
import re
import json
from pathlib import Path
from collections import defaultdict
import html
from datetime import datetime

class HospitalWebsiteAnalyzer:
    def __init__(self, directory_path):
        self.directory = Path(directory_path)
        self.results = {}
        self.all_files = []
        self.internal_links = defaultdict(list)
        self.broken_links = defaultdict(list)

    def scan_files(self):
        """Scan directory for HTML files"""
        self.all_files = list(self.directory.glob("*.html")) + list(self.directory.glob("*.htm"))
        print(f"✓ Found {len(self.all_files)} HTML files")
        return self.all_files

    def extract_seo_elements(self, file_path, content):
        """Extract all SEO and structural elements"""
        result = {
            'filename': file_path.name,
            'file_size': len(content),
            'title': '',
            'meta_description': '',
            'meta_keywords': '',
            'canonical': '',
            'h1_tags': [],
            'h2_tags': [],
            'h3_tags': [],
            'images_without_alt': [],
            'images_total': 0,
            'internal_links': [],
            'external_links': [],
            'tel_links': [],
            'mailto_links': [],
            'has_schema': False,
            'schema_types': [],
            'has_viewport': False,
            'has_charset': False,
            'has_og_tags': False,
            'has_twitter_cards': False,
            'has_favicon': False,
            'has_google_analytics': False,
            'has_gtm': False,
            'has_fb_pixel': False,
            'load_speed_issues': [],
            'accessibility_issues': [],
            'seo_score': 0,
            'word_count': 0,
            'content_to_code_ratio': 0,
            'mobile_friendly': False,
            'page_speed_hints': [],
            'missing_elements': []
        }

        # Title
        title_match = re.search(r'<title[^>]*>(.*?)</title>', content, re.IGNORECASE | re.DOTALL)
        if title_match:
            result['title'] = html.unescape(title_match.group(1).strip())
            result['title_length'] = len(result['title'])

        # Meta description - using simpler pattern
        desc_match = re.search(r'<meta[^>]*name=["\']description["\'][^>]*content=["\']([^"\']+)["\']', content, re.IGNORECASE)
        if not desc_match:
            desc_match = re.search(r'<meta[^>]*content=["\']([^"\']+)["\'][^>]*name=["\']description["\']', content, re.IGNORECASE)
        if desc_match:
            result['meta_description'] = desc_match.group(1)
            result['meta_description_length'] = len(result['meta_description'])

        # Meta keywords
        keywords_match = re.search(r'<meta[^>]*name=["\']keywords["\'][^>]*content=["\']([^"\']+)["\']', content, re.IGNORECASE)
        if keywords_match:
            result['meta_keywords'] = keywords_match.group(1)

        # Canonical
        canonical_match = re.search(r'<link[^>]*rel=["\']canonical["\'][^>]*href=["\']([^"\']+)["\']', content, re.IGNORECASE)
        if canonical_match:
            result['canonical'] = canonical_match.group(1)

        # Viewport
        result['has_viewport'] = bool(re.search(r'<meta[^>]*name=["\']viewport["\']', content, re.IGNORECASE))

        # Charset
        result['has_charset'] = bool(re.search(r'<meta[^>]*charset=', content, re.IGNORECASE))

        # Open Graph
        result['has_og_tags'] = bool(re.search(r'<meta[^>]*property=["\']og:', content, re.IGNORECASE))

        # Twitter Cards
        result['has_twitter_cards'] = bool(re.search(r'<meta[^>]*name=["\']twitter:', content, re.IGNORECASE))

        # Headings
        result['h1_tags'] = re.findall(r'<h1[^>]*>(.*?)</h1>', content, re.IGNORECASE | re.DOTALL)
        result['h2_tags'] = re.findall(r'<h2[^>]*>(.*?)</h2>', content, re.IGNORECASE | re.DOTALL)
        result['h3_tags'] = re.findall(r'<h3[^>]*>(.*?)</h3>', content, re.IGNORECASE | re.DOTALL)

        # Clean HTML tags from headings for length analysis
        result['h1_texts'] = [re.sub(r'<[^>]+>', '', h).strip() for h in result['h1_tags']]
        result['h2_texts'] = [re.sub(r'<[^>]+>', '', h).strip() for h in result['h2_tags']]

        # Images
        img_tags = re.findall(r'<img[^>]*>', content, re.IGNORECASE)
        result['images_total'] = len(img_tags)
        for img in img_tags:
            if not re.search(r'alt=["\']', img, re.IGNORECASE) or re.search(r'alt=["\']["\']', img, re.IGNORECASE):
                src_match = re.search(r'src=["\']([^"\']+)["\']', img, re.IGNORECASE)
                result['images_without_alt'].append(src_match.group(1) if src_match else 'unknown')

        # Links analysis
        all_links = re.findall(r'<a[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', content, re.IGNORECASE | re.DOTALL)
        for href, text in all_links:
            text_clean = re.sub(r'<[^>]+>', '', text).strip()
            if href.startswith('http'):
                result['external_links'].append({'url': href, 'text': text_clean})
            elif href.startswith('tel:'):
                result['tel_links'].append(href)
            elif href.startswith('mailto:'):
                result['mailto_links'].append(href)
            elif href.endswith('.html') or href.endswith('.htm') or href.startswith('/') or href.startswith('./') or (not href.startswith('#') and not href.startswith('javascript')):
                result['internal_links'].append({'url': href, 'text': text_clean})
                self.internal_links[file_path.name].append(href)

        # Schema markup
        schema_scripts = re.findall(r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', content, re.IGNORECASE | re.DOTALL)
        result['has_schema'] = len(schema_scripts) > 0
        for script in schema_scripts:
            try:
                data = json.loads(script.strip())
                if isinstance(data, dict):
                    result['schema_types'].append(data.get('@type', 'Unknown'))
                elif isinstance(data, list):
                    for item in data:
                        if isinstance(item, dict):
                            result['schema_types'].append(item.get('@type', 'Unknown'))
            except:
                pass

        # Analytics detection
        result['has_google_analytics'] = bool(re.search(r'google-analytics\.com|gtag\(|ga\(|_gaq', content, re.IGNORECASE))
        result['has_gtm'] = bool(re.search(r'googletagmanager\.com|GTM-[A-Z0-9]+', content, re.IGNORECASE))
        result['has_fb_pixel'] = bool(re.search(r'facebook\.com/tr|fbq\(', content, re.IGNORECASE))

        # Favicon
        result['has_favicon'] = bool(re.search(r'<link[^>]*rel=["\'].*icon["\']', content, re.IGNORECASE))

        # Word count (rough estimate from text content)
        text_content = re.sub(r'<[^>]+>', ' ', content)
        text_content = re.sub(r'\s+', ' ', text_content)
        result['word_count'] = len(text_content.split())

        # Content to code ratio
        result['content_to_code_ratio'] = round((len(text_content) / len(content)) * 100, 2)

        # Mobile friendly indicators
        result['mobile_friendly'] = result['has_viewport'] and 'width=device-width' in content

        # Performance hints
        if len(content) > 500000:  # 500KB
            result['load_speed_issues'].append('Large file size (>500KB)')
        if len(re.findall(r'<img[^>]*>', content, re.IGNORECASE)) > 20:
            result['load_speed_issues'].append('Many images (>20)')
        if not re.search(r'loading=["\']lazy["\']', content, re.IGNORECASE):
            result['load_speed_issues'].append('No lazy loading on images')
        if not re.search(r'defer|async', content, re.IGNORECASE):
            result['load_speed_issues'].append('Scripts without defer/async')

        # Accessibility
        if not result['has_viewport']:
            result['accessibility_issues'].append('Missing viewport meta')
        if result['images_without_alt']:
            result['accessibility_issues'].append(f"{len(result['images_without_alt'])} images without alt text")
        if not re.search(r'aria-label|aria-labelledby', content, re.IGNORECASE):
            result['accessibility_issues'].append('No ARIA labels found')
        if not re.search(r'<button[^>]*aria-label', content, re.IGNORECASE):
            result['accessibility_issues'].append('Buttons may lack aria-labels')

        # Calculate SEO Score
        score = 0
        checks = {
            'Title present': bool(result['title']),
            'Title length 50-60 chars': 50 <= len(result.get('title', '')) <= 60,
            'Meta description present': bool(result['meta_description']),
            'Meta description 150-160 chars': 150 <= len(result.get('meta_description', '')) <= 160,
            'Viewport meta present': result['has_viewport'],
            'Charset defined': result['has_charset'],
            'H1 tag present': bool(result['h1_tags']),
            'Only one H1': len(result['h1_tags']) == 1,
            'Schema markup present': result['has_schema'],
            'Images have alt text': len(result['images_without_alt']) == 0,
            'Canonical tag present': bool(result['canonical']),
            'Open Graph tags': result['has_og_tags'],
            'Twitter Cards': result['has_twitter_cards'],
            'Favicon present': result['has_favicon'],
            'Internal links present': len(result['internal_links']) > 0,
            'Word count > 300': result['word_count'] > 300
        }

        result['seo_checks'] = checks
        result['seo_score'] = round((sum(checks.values()) / len(checks)) * 100)

        # Missing critical elements
        if not result['title']:
            result['missing_elements'].append('Title tag')
        if not result['meta_description']:
            result['missing_elements'].append('Meta description')
        if not result['has_viewport']:
            result['missing_elements'].append('Viewport meta tag')
        if not result['has_charset']:
            result['missing_elements'].append('Charset declaration')
        if not result['h1_tags']:
            result['missing_elements'].append('H1 heading')
        if not result['has_schema']:
            result['missing_elements'].append('Schema markup')
        if not result['canonical']:
            result['missing_elements'].append('Canonical tag')
        if not result['has_og_tags']:
            result['missing_elements'].append('Open Graph tags')

        return result

    def check_broken_links(self):
        """Check for broken internal links"""
        existing_files = {f.name.lower() for f in self.all_files}

        for source_file, links in self.internal_links.items():
            for link in links:
                # Clean up the link
                clean_link = link.split('#')[0].split('?')[0]  # Remove anchors and query params
                if not clean_link:
                    continue

                # Handle different path formats
                if clean_link.startswith('./'):
                    clean_link = clean_link[2:]
                if clean_link.startswith('/'):
                    clean_link = clean_link[1:]

                # Check if file exists
                if clean_link and clean_link.lower() not in existing_files:
                    # Also check without .html extension
                    if not (clean_link + '.html').lower() in existing_files:
                        if clean_link != 'index.html':  # index.html is usually the default
                            self.broken_links[source_file].append(link)

    def analyze_all(self):
        """Run complete analysis"""
        print("\n🔍 Analyzing files...")
        self.scan_files()

        for i, file_path in enumerate(self.all_files, 1):
            try:
                print(f"   [{i}/{len(self.all_files)}] Analyzing {file_path.name}...")
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()

                analysis = self.extract_seo_elements(file_path, content)
                self.results[file_path.name] = analysis
            except Exception as e:
                print(f"   ❌ Error analyzing {file_path.name}: {e}")
                self.results[file_path.name] = {'error': str(e)}

        print("\n🔗 Checking for broken links...")
        self.check_broken_links()
        print(f"✓ Analysis complete!")
        return self.results

    def generate_report(self):
        """Generate comprehensive report"""
        report = []
        report.append("=" * 80)
        report.append("SV HEART CARE WEBSITE - COMPLETE SEO & STRUCTURE AUDIT REPORT")
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("=" * 80)
        report.append("")

        # Filter out error pages for ranking
        valid_results = {k: v for k, v in self.results.items() if 'error' not in v}

        # Sort by SEO score
        sorted_pages = sorted(valid_results.items(), key=lambda x: x[1].get('seo_score', 0), reverse=True)

        # BEST PAGE
        if sorted_pages:
            best_page = sorted_pages[0]
            report.append("🏆 BEST PERFORMING PAGE:")
            report.append("-" * 40)
            report.append(f"File: {best_page[0]}")
            report.append(f"SEO Score: {best_page[1].get('seo_score', 0)}/100")
            report.append(f"Title: {best_page[1].get('title', 'N/A')}")
            report.append(f"Word Count: {best_page[1].get('word_count', 0):,}")
            report.append(f"Internal Links: {len(best_page[1].get('internal_links', []))}")
            report.append("")

        # RANKING OF ALL PAGES
        report.append("📊 PAGE RANKINGS (by SEO Score):")
        report.append("-" * 40)
        for i, (filename, data) in enumerate(sorted_pages, 1):
            score = data.get('seo_score', 0)
            title = data.get('title', 'No Title')[:50]
            status = "✅" if score >= 80 else "⚠️" if score >= 60 else "❌"
            report.append(f"{i:2d}. {status} {filename:40s} | Score: {score:3d}/100 | {title}")
        report.append("")

        # DETAILED BREAKDOWN PER PAGE
        report.append("🔍 DETAILED ANALYSIS BY PAGE:")
        report.append("=" * 80)

        for filename, data in sorted_pages:
            report.append(f"\n{'─' * 60}")
            report.append(f"📄 {filename}")
            report.append(f"{'─' * 60}")

            # Basic Info
            report.append(f"\n   SEO Score: {data.get('seo_score', 0)}/100")
            report.append(f"   File Size: {data.get('file_size', 0):,} bytes")
            report.append(f"   Word Count: {data.get('word_count', 0):,}")
            report.append(f"   Content/Code Ratio: {data.get('content_to_code_ratio', 0)}%")

            # Title Analysis
            report.append(f"\n   📝 TITLE:")
            title = data.get('title', 'NOT FOUND')
            report.append(f"      {title}")
            title_len = len(title)
            if title_len < 30:
                report.append(f"      ⚠️  Title too short ({title_len} chars) - aim for 50-60")
            elif title_len > 70:
                report.append(f"      ⚠️  Title too long ({title_len} chars) - may be truncated in SERP")
            else:
                report.append(f"      ✅ Good length ({title_len} chars)")

            # Meta Description
            report.append(f"\n   📝 META DESCRIPTION:")
            desc = data.get('meta_description', 'NOT FOUND')
            if desc:
                report.append(f"      {desc[:100]}{'...' if len(desc) > 100 else ''}")
                desc_len = len(desc)
                if desc_len < 120:
                    report.append(f"      ⚠️  Description too short ({desc_len} chars) - aim for 150-160")
                elif desc_len > 170:
                    report.append(f"      ⚠️  Description too long ({desc_len} chars) - may be truncated")
                else:
                    report.append(f"      ✅ Good length ({desc_len} chars)")
            else:
                report.append(f"      ❌ MISSING - Critical for SEO!")

            # Headings
            report.append(f"\n   📋 HEADINGS:")
            h1_count = len(data.get('h1_tags', []))
            h2_count = len(data.get('h2_tags', []))
            h3_count = len(data.get('h3_tags', []))

            if h1_count == 0:
                report.append(f"      ❌ No H1 tag - Critical!")
            elif h1_count > 1:
                report.append(f"      ⚠️  Multiple H1 tags ({h1_count}) - should be only 1")
            else:
                report.append(f"      ✅ 1 H1 tag")
                h1_text = data.get('h1_texts', [''])[0]
                report.append(f"         {h1_text[:80]}{'...' if len(h1_text) > 80 else ''}")

            report.append(f"      H2 tags: {h2_count} | H3 tags: {h3_count}")

            # Images
            report.append(f"\n   🖼️  IMAGES:")
            total_img = data.get('images_total', 0)
            missing_alt = len(data.get('images_without_alt', []))
            report.append(f"      Total: {total_img} | Without Alt: {missing_alt}")
            if missing_alt > 0:
                report.append(f"      ⚠️  Missing alt on: {', '.join(data['images_without_alt'][:3])}")

            # Schema
            report.append(f"\n   🏗️  SCHEMA MARKUP:")
            if data.get('has_schema'):
                report.append(f"      ✅ Present")
                for stype in data.get('schema_types', []):
                    report.append(f"         - {stype}")
            else:
                report.append(f"      ❌ Missing - Add JSON-LD schema!")

            # Links
            report.append(f"\n   🔗 LINKS:")
            internal = len(data.get('internal_links', []))
            external = len(data.get('external_links', []))
            tel = len(data.get('tel_links', []))
            report.append(f"      Internal: {internal} | External: {external} | Tel: {tel}")

            # Technical
            report.append(f"\n   ⚙️  TECHNICAL:")
            tech_checks = [
                ('Viewport', data.get('has_viewport')),
                ('Charset', data.get('has_charset')),
                ('Canonical', bool(data.get('canonical'))),
                ('Open Graph', data.get('has_og_tags')),
                ('Twitter Cards', data.get('has_twitter_cards')),
                ('Favicon', data.get('has_favicon'))
            ]
            for name, status in tech_checks:
                icon = "✅" if status else "❌"
                report.append(f"      {icon} {name}")

            # Issues
            if data.get('missing_elements'):
                report.append(f"\n   ❌ MISSING ELEMENTS:")
                for item in data['missing_elements']:
                    report.append(f"      - {item}")

            if data.get('load_speed_issues'):
                report.append(f"\n   🐌 SPEED ISSUES:")
                for item in data['load_speed_issues']:
                    report.append(f"      - {item}")

            if data.get('accessibility_issues'):
                report.append(f"\n   ♿ ACCESSIBILITY ISSUES:")
                for item in data['accessibility_issues']:
                    report.append(f"      - {item}")

            # Broken links from this page
            if filename in self.broken_links:
                report.append(f"\n   🔴 BROKEN LINKS:")
                for link in self.broken_links[filename]:
                    report.append(f"      - {link}")

        # SUMMARY & RECOMMENDATIONS
        report.append(f"\n\n{'=' * 80}")
        report.append("📈 SUMMARY & PRIORITY FIXES")
        report.append(f"{'=' * 80}")

        # Calculate averages
        if valid_results:
            avg_score = sum(d.get('seo_score', 0) for d in valid_results.values()) / len(valid_results)
            report.append(f"\nAverage SEO Score: {avg_score:.1f}/100")
            report.append(f"Total Pages Analyzed: {len(valid_results)}")

        # Critical issues count
        missing_titles = sum(1 for d in valid_results.values() if not d.get('title'))
        missing_desc = sum(1 for d in valid_results.values() if not d.get('meta_description'))
        missing_h1 = sum(1 for d in valid_results.values() if not d.get('h1_tags'))
        missing_schema = sum(1 for d in valid_results.values() if not d.get('has_schema'))
        missing_viewport = sum(1 for d in valid_results.values() if not d.get('has_viewport'))

        report.append(f"\n🚨 CRITICAL ISSUES ACROSS SITE:")
        report.append(f"   Pages missing titles: {missing_titles}")
        report.append(f"   Pages missing meta descriptions: {missing_desc}")
        report.append(f"   Pages missing H1 tags: {missing_h1}")
        report.append(f"   Pages missing schema markup: {missing_schema}")
        report.append(f"   Pages missing viewport: {missing_viewport}")
        report.append(f"   Pages with broken internal links: {len(self.broken_links)}")

        # Priority actions
        report.append(f"\n🎯 TOP PRIORITY ACTIONS:")
        priorities = []
        counter = 1

        if missing_titles > 0:
            priorities.append(f"{counter}. Fix {missing_titles} pages missing title tags (Critical for SEO)")
            counter += 1
        if missing_desc > 0:
            priorities.append(f"{counter}. Add meta descriptions to {missing_desc} pages (Critical for CTR)")
            counter += 1
        if missing_h1 > 0:
            priorities.append(f"{counter}. Add H1 tags to {missing_h1} pages (Critical for structure)")
            counter += 1
        if missing_schema > 0:
            priorities.append(f"{counter}. Add Schema markup to {missing_schema} pages (Rich snippets)")
            counter += 1
        if self.broken_links:
            total_broken = sum(len(v) for v in self.broken_links.values())
            priorities.append(f"{counter}. Fix {total_broken} broken internal links across {len(self.broken_links)} pages")
            counter += 1
        if missing_viewport > 0:
            priorities.append(f"{counter}. Add viewport meta to {missing_viewport} pages (Mobile requirement)")
            counter += 1

        # Check for specific page types
        has_contact = any('contact' in f.lower() for f in valid_results.keys())
        has_about = any('about' in f.lower() for f in valid_results.keys())
        has_services = any('service' in f.lower() for f in valid_results.keys())

        if not has_contact:
            priorities.append(f"{counter}. Create contact.html page (Missing critical page)")
            counter += 1
        if not has_about:
            priorities.append(f"{counter}. Create about.html page (Missing critical page)")
            counter += 1
        if not has_services:
            priorities.append(f"{counter}. Create services.html page (Missing critical page)")
            counter += 1

        for p in priorities:
            report.append(f"   {p}")

        # Content opportunities
        report.append(f"\n💡 CONTENT OPPORTUNITIES:")
        low_content = [(f, d) for f, d in valid_results.items() if d.get('word_count', 0) < 300]
        if low_content:
            report.append(f"   Expand content on these pages (< 300 words):")
            for f, d in sorted(low_content, key=lambda x: x[1].get('word_count', 0))[:10]:
                wc = d.get('word_count', 0)
                report.append(f"      - {f} ({wc} words)")
        else:
            report.append(f"   ✅ All pages have good content volume (>300 words)")

        # High performing pages
        high_performers = [(f, d) for f, d in valid_results.items() if d.get('seo_score', 0) >= 80]
        if high_performers:
            report.append(f"\n⭐ HIGH PERFORMING PAGES (Score 80+):")
            for f, d in high_performers:
                report.append(f"   ✅ {f} ({d.get('seo_score', 0)}/100)")

        # Pages needing immediate attention
        poor_performers = [(f, d) for f, d in valid_results.items() if d.get('seo_score', 0) < 50]
        if poor_performers:
            report.append(f"\n🆘 PAGES NEEDING IMMEDIATE ATTENTION (Score <50):")
            for f, d in poor_performers:
                report.append(f"   ❌ {f} ({d.get('seo_score', 0)}/100)")

        return "\n".join(report)

    def export_json(self, output_file='analysis_results.json'):
        """Export results to JSON for further processing"""
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)
        print(f"\n📄 Detailed results exported to: {output_file}")

def main():
    # Get directory from user or use current directory
    import sys

    if len(sys.argv) > 1:
        directory = sys.argv[1]
    else:
        # Try to auto-detect or use current directory
        directory = input("Enter the path to your website folder (or press Enter for current directory): ").strip()
        if not directory:
            directory = "."

    if not os.path.exists(directory):
        print(f"❌ Error: Directory '{directory}' not found!")
        print("Usage: python analyzer.py [path_to_website_folder]")
        return

    print("\n" + "=" * 60)
    print("SV HEART CARE WEBSITE ANALYZER")
    print("=" * 60)
    print(f"Analyzing directory: {os.path.abspath(directory)}")

    # Run analysis
    analyzer = HospitalWebsiteAnalyzer(directory)
    analyzer.analyze_all()

    # Generate and save report
    report = analyzer.generate_report()

    report_file = f"SEO_REPORT_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report)

    print(f"\n✅ Report saved to: {report_file}")

    # Also export JSON
    analyzer.export_json()

    # Print summary to console
    print("\n" + "=" * 60)
    print("QUICK SUMMARY")
    print("=" * 60)

    valid_results = {k: v for k, v in analyzer.results.items() if 'error' not in v}
    if valid_results:
        avg_score = sum(d.get('seo_score', 0) for d in valid_results.values()) / len(valid_results)
        best_page = max(valid_results.items(), key=lambda x: x[1].get('seo_score', 0))
        worst_page = min(valid_results.items(), key=lambda x: x[1].get('seo_score', 0))

        print(f"Total Pages: {len(valid_results)}")
        print(f"Average SEO Score: {avg_score:.1f}/100")
        print(f"Best Page: {best_page[0]} ({best_page[1].get('seo_score', 0)}/100)")
        print(f"Needs Work: {worst_page[0]} ({worst_page[1].get('seo_score', 0)}/100)")

        if analyzer.broken_links:
            print(f"⚠️  Broken Links Found: {sum(len(v) for v in analyzer.broken_links.values())} in {len(analyzer.broken_links)} pages")

    print("\nOpen the report file for complete details.")

if __name__ == "__main__":
    main()
