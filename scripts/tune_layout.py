import re
import subprocess
import sys
from pypdf import PdfReader

def update_style_file(leading, parskip):
    path = 'manuscript/02_Source/styles/general-style.sty'
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Replace leading: \fontsize{9.0pt}{XXpt}\selectfont inside AtBeginDocument
    content = re.sub(
        r'\\AtBeginDocument\{\s*\\fontsize\{9\.0pt\}\{\d+\.\d+pt\}\\selectfont',
        f'\\\\AtBeginDocument{{\n    \\\\fontsize{{9.0pt}}{{{leading:.1f}pt}}\\\\selectfont',
        content
    )
    # Replace parskip
    content = re.sub(
        r'\\setlength\{\\parskip\}\{[^}]+\}',
        f'\\\\setlength{{\\\\parskip}}{{{parskip:.1f}pt plus 1.0pt minus 0.5pt}}',
        content
    )

    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)

def compile_pdf():
    # Run compile.ps1 in manuscript directory
    p = subprocess.run(
        ['powershell', '.\\compile.ps1', '-Main'],
        cwd='manuscript/02_Source',
        capture_output=True,
        text=True
    )
    return p.returncode == 0

def check_pdf():
    pdf_path = 'manuscript/02_Source/main.pdf'
    try:
        reader = PdfReader(pdf_path)
        pages = len(reader.pages)
        conclusion_pages = []
        for idx, page in enumerate(reader.pages):
            text = page.extract_text()
            if 'conclusion' in text.lower():
                conclusion_pages.append(idx + 1)
        return pages, conclusion_pages
    except Exception as e:
        print(f"Error reading PDF: {e}")
        return None, None

# Try different configurations
best_config = None
results = []

# Search grid: leading from 10.2 to 11.5, parskip from 2.5 to 4.5
for leading in [10.2, 10.5, 10.8, 11.0, 11.2, 11.5]:
    for parskip in [2.5, 3.0, 3.5, 4.0]:
        print(f"Testing configuration: leading={leading:.1f}pt, parskip={parskip:.1f}pt...")
        update_style_file(leading, parskip)
        if compile_pdf():
            pages, conclusion_pages = check_pdf()
            if pages is not None:
                print(f"  Result -> Total Pages: {pages}, Conclusion Pages: {conclusion_pages}")
                results.append((leading, parskip, pages, conclusion_pages))
                # We want total pages == 8, and conclusion starting on page 7 or 8, and NOT on page 4 or 5 or 6
                if pages == 8 and all(cp >= 7 for cp in conclusion_pages):
                    print("  Found matching configuration!")
                    best_config = (leading, parskip)
                    break
            else:
                print("  Failed to check PDF.")
        else:
            print("  Compilation failed.")
    if best_config:
        break

if best_config:
    print(f"\nSUCCESS: Optimal configuration found! Leading={best_config[0]:.1f}pt, Parskip={best_config[1]:.1f}pt")
else:
    print("\nNo exact 8-page config found that meets the criteria. All tested results:")
    for r in results:
        print(f"  Leading: {r[0]:.1f}pt, Parskip: {r[1]:.1f}pt -> Pages: {r[2]}, Conclusion pages: {r[3]}")
